"""
Dataset upload API route.

Thin orchestration controller for the AquaLink data ingestion pipeline.

Pipeline:

    upload_service
          ↓
    validation_service
          ↓
    deterministic compatibility
          ↓
    optional AI #1 schema assistance
          ↓
    Python verification gate
          ↓
    shared compatibility rebuild
          ↓
    preprocessing_service
          ↓
    summary_service
          ↓
    visualization_service
          ↓
    AI #2 recommendation_service
          ↓
    final API response

Architecture rules:

    AI #1
        - advisory schema assistance only
        - may propose unresolved-column mappings
        - cannot override deterministic mappings
        - verified by Python before acceptance

    Visualization
        - deterministic Python / Matplotlib
        - only compatible modules
        - maximum three useful plots
        - non-fatal enrichment stage

    AI #2
        - recommendation generation only
        - receives completed pipeline evidence
        - cannot modify dataset or compatibility
        - cannot generate/execute code
        - non-fatal enrichment stage
        - deterministic fallback recommendations are used on failure

This controller is responsible only for:

    - HTTP request handling
    - pipeline orchestration
    - advisory AI verification coordination
    - HTTP-level exception translation

Business logic remains inside the corresponding service modules.
"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
import time
import shutil
from pathlib import Path

from app.core import constants
from auth.deps import get_current_user
from app.core.config import settings
from app.schemas.compatibility import (
    CompatibilityResult,
    DetectedColumn,
)
from app.schemas.request import DatasetUploadMetadata
from app.schemas.response import (
    DatasetUploadResponse,
    ErrorResponse,
)
from app.services.ai_service import get_schema_suggestions
from app.services.compatibility_service import (
    build_compatibility_result,
    evaluate_compatibility,
)
from app.services.preprocessing_service import preprocess_dataset
from app.services.recommendation_service import (
    generate_recommendations,
)
from app.services.summary_service import generate_summary
from app.services.upload_service import (
    UploadPersistenceError,
    UploadValidationError,
    save_uploaded_dataset,
)
from app.services.validation_service import (
    DatasetNotFoundError,
    DatasetReadError,
    validate_dataset,
)
from app.services.visualization_service import (
    generate_visualizations,
    _get_visualization_output_directory,
)


def _cleanup_old_temp_files():
    """Retain only the newest 2 dataset upload artifact sets."""
    try:
        temp_dir = Path(settings.TEMP_UPLOAD_DIR)
        
        # 1. Cleanup uploaded raw CSV files
        if temp_dir.exists():
            files = [p for p in temp_dir.iterdir() if p.is_file()]
            files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            for p in files[2:]:
                try:
                    p.unlink()
                except Exception:
                    pass

        # 2. Cleanup visualization subdirectories
        vis_dir = temp_dir / "visualizations"
        if vis_dir.exists():
            directories = [p for p in vis_dir.iterdir() if p.is_dir()]
            directories.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            for p in directories[2:]:
                try:
                    shutil.rmtree(p)
                except Exception:
                    pass
    except Exception as exc:
        logger.warning(f"Error during temp artifact cleanup: {exc}")


logger = logging.getLogger(__name__)


# ============================================================================
# AI #1 CONFIGURATION
# ============================================================================

# Minimum confidence required before an AI #1 schema mapping can enter
# the second Python verification gate in this controller.

_MIN_AI_CONFIDENCE_THRESHOLD = 0.65


# ============================================================================
# ROUTER
# ============================================================================

router = APIRouter(
    prefix="/datasets",
    tags=["Dataset Upload"],
)


# ============================================================================
# ERROR RESPONSE HELPER
# ============================================================================


def _build_error_response(
    stage: str,
    error_code: str,
    message: str,
    details: str | None = None,
) -> dict[str, Any]:
    """
    Build the structured error payload used by HTTPException.

    Args:
        stage:
            Pipeline stage where the failure occurred.

        error_code:
            Stable machine-readable error code.

        message:
            Human-readable error message.

        details:
            Optional technical details.

    Returns:
        Serialized ErrorResponse dictionary.
    """

    return ErrorResponse(
        status="failed",
        stage=stage,
        error_code=error_code,
        message=message,
        details=details,
    ).model_dump()


# ============================================================================
# AI #1 SAMPLE EXTRACTION
# ============================================================================


def _extract_sample_values(
    dataframe: pd.DataFrame,
    unknown_columns: list[str],
) -> dict[str, list[Any]]:
    """
    Extract up to three non-null sample values for each unresolved column.

    This function performs no cleaning or transformation.

    The resulting samples are only advisory context for AI #1.

    Args:
        dataframe:
            Parsed dataset returned by validation_service.

        unknown_columns:
            Columns unresolved by deterministic compatibility matching.

    Returns:
        Mapping of column name to a small list of sample values.
    """

    samples: dict[str, list[Any]] = {}

    for column_name in unknown_columns:

        if column_name not in dataframe.columns:
            continue

        non_null_values = (
            dataframe[column_name]
            .dropna()
            .tolist()
        )

        samples[column_name] = non_null_values[:3]

    return samples


# ============================================================================
# AI #1 — VERIFIED SCHEMA ASSISTANCE
# ============================================================================


def _apply_verified_ai_suggestions(
    compatibility_result: CompatibilityResult,
    dataframe: pd.DataFrame,
) -> CompatibilityResult:
    """
    Apply AI #1 schema suggestions only after strict Python verification.

    Flow:

        deterministic compatibility
                ↓
        unresolved columns?
                ↓
        AI enabled/configured?
                ↓
        one bounded AI call
                ↓
        Python verification
                ↓
        safe mappings only
                ↓
        shared compatibility rebuild
                ↓
        final module-aware compatibility result

    Deterministic compatibility remains the source of truth.

    AI #1 is allowed to propose mappings only for unresolved columns.

    Verification rules:

        1. Original column must be unresolved.
        2. Original column must exist in the DataFrame.
        3. Target must be a recognized canonical field.
        4. "unknown" cannot be accepted as a mapping.
        5. Deterministic mappings can never be overwritten.
        6. A canonical field cannot be assigned twice.
        7. Semantic modifier protection is rechecked.
        8. Confidence must meet the controller threshold.

    Any failure preserves the original deterministic result.
    """

    # ------------------------------------------------------------------------
    # 1. Nothing to resolve.
    # ------------------------------------------------------------------------

    if not compatibility_result.unknown_columns:
        return compatibility_result

    # ------------------------------------------------------------------------
    # 2. AI disabled.
    # ------------------------------------------------------------------------

    if not settings.ENABLE_AI_SCHEMA_ASSISTANCE:
        return compatibility_result

    # ------------------------------------------------------------------------
    # 3. API key unavailable.
    # ------------------------------------------------------------------------

    api_key = (
        settings.GEMINI_API_KEY.strip()
        if settings.GEMINI_API_KEY
        else ""
    )

    if not api_key:
        return compatibility_result

    try:

        # --------------------------------------------------------------------
        # 4. Build bounded AI context.
        # --------------------------------------------------------------------

        sample_values = _extract_sample_values(
            dataframe=dataframe,
            unknown_columns=(
                compatibility_result.unknown_columns
            ),
        )

        already_matched = {
            column.original_name: column.detected_as
            for column in compatibility_result.detected_columns
            if column.detected_as != "unknown"
        }

        # --------------------------------------------------------------------
        # 5. Ask AI #1 for advisory suggestions.
        # --------------------------------------------------------------------

        ai_result = get_schema_suggestions(
            unknown_columns=(
                compatibility_result.unknown_columns
            ),
            sample_values=sample_values,
            missing_required=(
                compatibility_result.required_columns_missing
            ),
            already_matched=already_matched,
        )

        # AI failure/disable/no-key is non-fatal.
        if (
            ai_result.status != "success"
            or not ai_result.suggestions
        ):
            return compatibility_result

        # --------------------------------------------------------------------
        # 6. Verification state.
        # --------------------------------------------------------------------

        allowed_canonical = set(
            constants.ALL_CANONICAL_COLUMNS
        )

        deterministic_matched_targets = set(
            already_matched.values()
        )

        assigned_targets: set[str] = set(
            deterministic_matched_targets
        )

        unresolved_set = set(
            compatibility_result.unknown_columns
        )

        safe_accepted_mappings: dict[
            str,
            tuple[str, float],
        ] = {}

        # --------------------------------------------------------------------
        # 7. Verify AI suggestions.
        # --------------------------------------------------------------------

        for suggestion in ai_result.suggestions:

            original_name = suggestion.original_name

            target = (
                suggestion.suggested_canonical_name
                .strip()
                .lower()
            )

            try:
                confidence = float(
                    suggestion.confidence
                )
            except (TypeError, ValueError):
                continue

            # Rule 1: must still be unresolved.
            if original_name not in unresolved_set:
                continue

            # Rule 2: must exist in actual DataFrame.
            if original_name not in dataframe.columns:
                continue

            # Rule 3: must be a known canonical field.
            if (
                target == "unknown"
                or target not in allowed_canonical
            ):
                continue

            # Rule 4: deterministic mappings are immutable.
            if target in deterministic_matched_targets:
                continue

            # Rule 5: prevent duplicate canonical assignment.
            if target in assigned_targets:
                continue

            # Rule 6: semantic modifier protection.
            normalized_words = (
                original_name
                .replace("_", " ")
                .replace("-", " ")
                .replace(".", " ")
                .replace("/", " ")
                .split()
            )

            words = [
                word.strip().lower()
                for word in normalized_words
            ]

            if any(
                word in constants.DISQUALIFYING_MODIFIER_WORDS
                for word in words
            ):
                continue

            # Rule 7: confidence threshold.
            if confidence < _MIN_AI_CONFIDENCE_THRESHOLD:
                continue

            # Passed every verification rule.
            safe_accepted_mappings[original_name] = (
                target,
                confidence,
            )

            assigned_targets.add(target)

        # --------------------------------------------------------------------
        # 8. No safe mappings.
        # --------------------------------------------------------------------

        if not safe_accepted_mappings:
            return compatibility_result

        # --------------------------------------------------------------------
        # 9. Merge verified mappings.
        # --------------------------------------------------------------------

        updated_detected_columns: list[DetectedColumn] = []

        for column in compatibility_result.detected_columns:

            if column.original_name in safe_accepted_mappings:

                target, confidence = (
                    safe_accepted_mappings[
                        column.original_name
                    ]
                )

                updated_detected_columns.append(
                    DetectedColumn(
                        original_name=column.original_name,
                        detected_as=target,
                        confidence=confidence,
                    )
                )

            else:
                updated_detected_columns.append(column)

        # --------------------------------------------------------------------
        # 10. Rebuild through compatibility service.
        #
        # This is critical: compatibility_service remains the sole owner of
        # module detection, compatibility score, missing/available modules,
        # and compatibility recommendations.
        # --------------------------------------------------------------------

        return build_compatibility_result(
            filename=compatibility_result.filename,
            detected_columns=updated_detected_columns,
        )

    except Exception as exc:

        logger.warning(
            (
                "Unexpected error during AI #1 schema assistance; "
                "preserving deterministic compatibility result: %s"
            ),
            exc,
            exc_info=True,
        )

        return compatibility_result


# ============================================================================
# NON-FATAL VISUALIZATION STAGE
# ============================================================================


def _generate_visualizations_safely(
    dataframe: pd.DataFrame,
    compatibility_result: CompatibilityResult,
):
    """
    Generate deterministic visualizations without allowing visualization
    problems to break the ingestion pipeline.

    Visualization is an enrichment stage after successful preprocessing.

    Returns:
        VisualizationResult from visualization_service, or a safe skipped
        result when an unexpected service-level error occurs.
    """

    try:

        visualization_result = generate_visualizations(
            dataframe=dataframe,
            compatibility_result=compatibility_result,
        )

        logger.info(
            (
                "Visualization stage for '%s': status=%s, plots=%d"
            ),
            compatibility_result.filename,
            visualization_result.status,
            len(visualization_result.visualizations),
        )

        return visualization_result

    except Exception as exc:

        logger.warning(
            (
                "Visualization stage failed for '%s'. "
                "Continuing ingestion without visualizations: %s"
            ),
            compatibility_result.filename,
            exc,
            exc_info=True,
        )

        # Import locally so the normal module import path remains clean.
        from app.schemas.visualization import VisualizationResult

        return VisualizationResult(
            status="failed",
            visualizations=[],
            message=(
                "Visualization generation was unavailable. "
                "The dataset ingestion pipeline completed successfully."
            ),
        )


# ============================================================================
# NON-FATAL AI #2 RECOMMENDATION STAGE
# ============================================================================


def _generate_recommendations_safely(
    validation_result,
    compatibility_result: CompatibilityResult,
    preprocessing_result,
    summary_result,
    visualization_result,
):
    """
    Generate AI #2 recommendations without allowing recommendation
    generation to break ingestion.

    The recommendation service already provides deterministic fallback
    recommendations and internally handles AI failures.

    This controller-level guard exists as a second safety boundary so a
    future recommendation-service bug cannot turn a successful ingestion
    into an HTTP 500 response.

    Returns:
        RecommendationResult.
    """

    try:

        recommendation_result = generate_recommendations(
            validation_result=validation_result,
            compatibility_result=compatibility_result,
            preprocessing_result=preprocessing_result,
            summary_result=summary_result,
            visualization_result=visualization_result,
        )

        logger.info(
            (
                "Recommendation stage for '%s': "
                "status=%s, recommendations=%d"
            ),
            compatibility_result.filename,
            recommendation_result.status,
            len(recommendation_result.recommendations),
        )

        return recommendation_result

    except Exception as exc:

        logger.warning(
            (
                "AI #2 recommendation stage failed for '%s'. "
                "Continuing ingestion without AI recommendations: %s"
            ),
            compatibility_result.filename,
            exc,
            exc_info=True,
        )

        from app.schemas.recommendation import RecommendationResult

        return RecommendationResult(
            status="failed",
            recommendations=[],
            message=(
                "Recommendation generation was unavailable. "
                "The dataset ingestion pipeline completed successfully."
            ),
        )


# ============================================================================
# UPLOAD ENDPOINT
# ============================================================================


@router.post(
    "/upload",
    response_model=DatasetUploadResponse,
    status_code=status.HTTP_200_OK,
    summary="Upload and process a dataset",
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponse,
            "description": (
                "The uploaded file failed validation "
                "or could not be read."
            ),
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ErrorResponse,
            "description": (
                "The dataset does not support any "
                "AquaLink downstream module."
            ),
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": ErrorResponse,
            "description": (
                "An unexpected ingestion pipeline failure occurred."
            ),
        },
    },
)
async def upload_dataset(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    metadata: DatasetUploadMetadata = Depends(
        DatasetUploadMetadata.as_form
    ),
    current_user: dict = Depends(get_current_user),
) -> DatasetUploadResponse:
    """
    Run an uploaded dataset through the complete AquaLink pipeline.

    Main ingestion stages:

        1. Upload
        2. Validation
        3. Deterministic compatibility
        4. AI #1 schema assistance
        5. Python verification
        6. Module-aware compatibility rebuild
        7. Preprocessing
        8. Summary

    Post-ingestion enrichment stages:

        9. Deterministic visualization
        10. AI #2 researcher recommendations

    Important:

        Stages 9 and 10 are intentionally non-fatal.

        A dataset that successfully completes ingestion must still return
        HTTP 200 even if visualization or recommendation generation fails.
    """

    try:

        # Schedule temp artifacts cleanup
        background_tasks.add_task(_cleanup_old_temp_files)

        # =====================================================================
        # STAGE 1 — UPLOAD
        # =====================================================================

        saved_upload = await save_uploaded_dataset(
            file=file,
            metadata=metadata,
        )

        # =====================================================================
        # STAGE 2 — VALIDATION
        # =====================================================================

        validation_result, dataframe = validate_dataset(
            saved_upload
        )

        if not validation_result.is_valid:
            raise ValueError(
                (
                    "Dataset failed structural validation: "
                    "at least one row and one column are required."
                )
            )

        # =====================================================================
        # STAGE 3 — DETERMINISTIC COMPATIBILITY
        # =====================================================================

        compatibility_result = evaluate_compatibility(
            validation_result
        )

        logger.info(
            (
                "Deterministic compatibility for '%s': "
                "compatible=%s, score=%.2f, "
                "available_modules=%s, missing_modules=%s, "
                "unknown_columns=%s"
            ),
            validation_result.filename,
            compatibility_result.is_compatible,
            compatibility_result.compatibility_score,
            compatibility_result.available_modules,
            compatibility_result.missing_modules,
            compatibility_result.unknown_columns,
        )

        # =====================================================================
        # STAGE 4 — OPTIONAL AI #1 SCHEMA ASSISTANCE
        # =====================================================================

        compatibility_result = _apply_verified_ai_suggestions(
            compatibility_result=compatibility_result,
            dataframe=dataframe,
        )

        logger.info(
            (
                "Final compatibility for '%s': "
                "compatible=%s, score=%.2f, "
                "available_modules=%s, missing_modules=%s"
            ),
            validation_result.filename,
            compatibility_result.is_compatible,
            compatibility_result.compatibility_score,
            compatibility_result.available_modules,
            compatibility_result.missing_modules,
        )

        # =====================================================================
        # STAGE 5 — PREPROCESSING
        #
        # At least one compatible AquaLink module is required.
        # =====================================================================

        cleaned_dataframe, preprocessing_result = preprocess_dataset(
            dataframe=dataframe,
            validation_result=validation_result,
            compatibility_result=compatibility_result,
        )

        try:
            output_dir, dataset_slug = _get_visualization_output_directory(
                validation_result.filename
            )
            cleaned_dataframe.to_csv(output_dir / "clean_data.csv", index=False)
        except Exception as exc:
            logger.warning(f"Failed to write clean_data.csv for download: {exc}")

        # =====================================================================
        # STAGE 6 — SUMMARY
        # =====================================================================

        summary_result = generate_summary(
            dataframe=cleaned_dataframe,
            validation_result=validation_result,
            compatibility_result=compatibility_result,
            preprocessing_result=preprocessing_result,
        )

        # =====================================================================
        # STAGE 7 — VISUALIZATION
        #
        # IMPORTANT:
        #
        # Visualization occurs AFTER preprocessing, so plots use the
        # standardized/cleaned dataset rather than the raw DataFrame.
        #
        # Only modules already marked compatible by compatibility_service
        # may generate plots.
        #
        # Any visualization failure is non-fatal.
        # =====================================================================

        visualization_result = _generate_visualizations_safely(
            dataframe=cleaned_dataframe,
            compatibility_result=compatibility_result,
        )

        # =====================================================================
        # STAGE 8 — AI #2 RESEARCHER RECOMMENDATIONS
        #
        # AI #2 receives:
        #
        #     validation
        #     compatibility
        #     preprocessing
        #     summary
        #     visualization metadata
        #
        # It does NOT receive authority to modify any previous stage.
        #
        # Any failure is non-fatal.
        # =====================================================================

        recommendation_result = _generate_recommendations_safely(
            validation_result=validation_result,
            compatibility_result=compatibility_result,
            preprocessing_result=preprocessing_result,
            summary_result=summary_result,
            visualization_result=visualization_result,
        )

    # =========================================================================
    # UPLOAD ERRORS
    # =========================================================================

    except UploadValidationError as exc:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_build_error_response(
                stage="upload",
                error_code="UPLOAD_VALIDATION_ERROR",
                message=(
                    "The uploaded file failed validation."
                ),
                details=str(exc),
            ),
        ) from exc

    except UploadPersistenceError as exc:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=_build_error_response(
                stage="upload",
                error_code="UPLOAD_PERSISTENCE_ERROR",
                message=(
                    "The uploaded file could not be saved."
                ),
                details=str(exc),
            ),
        ) from exc

    # =========================================================================
    # VALIDATION ERRORS
    # =========================================================================

    except DatasetNotFoundError as exc:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=_build_error_response(
                stage="validation",
                error_code="DATASET_NOT_FOUND",
                message=(
                    "The uploaded dataset could not "
                    "be found for validation."
                ),
                details=str(exc),
            ),
        ) from exc

    except DatasetReadError as exc:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_build_error_response(
                stage="validation",
                error_code="DATASET_READ_ERROR",
                message=(
                    "The uploaded dataset could not "
                    "be read."
                ),
                details=str(exc),
            ),
        ) from exc

    # =========================================================================
    # COMPATIBILITY / PREPROCESSING ERRORS
    # =========================================================================

    except ValueError as exc:

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=_build_error_response(
                stage="preprocessing",
                error_code="INCOMPATIBLE_DATASET",
                message=(
                    "The dataset does not support "
                    "any AquaLink module."
                ),
                details=str(exc),
            ),
        ) from exc

    # =========================================================================
    # UNEXPECTED CORE PIPELINE ERRORS
    # =========================================================================

    except Exception as exc:

        logger.exception(
            "Unexpected error while processing uploaded dataset."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=_build_error_response(
                stage="pipeline",
                error_code="INTERNAL_ERROR",
                message=(
                    "An unexpected error occurred "
                    "while processing the dataset."
                ),
            ),
        ) from exc

    # =========================================================================
    # FINAL SUCCESS RESPONSE
    # =========================================================================
    #
    # IMPORTANT:
    #
    # DatasetUploadResponse must contain:
    #
    #     visualization_result
    #     recommendation_result
    #
    # otherwise FastAPI will not expose these new enrichment results.
    # ========================================================================

    return DatasetUploadResponse(
        filename=summary_result.filename,
        status="completed",
        message=summary_result.overall_summary,
        validation_result=validation_result,
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
        summary_result=summary_result,
        visualization_result=visualization_result,
        recommendation_result=recommendation_result,
    )