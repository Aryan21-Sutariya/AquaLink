"""
Response schemas for the AquaLink dataset ingestion pipeline.

This module defines the HTTP response contract returned by the dataset
upload endpoint after the complete AquaLink pipeline finishes.

Pipeline represented by the response:

    upload
        ↓
    validation
        ↓
    deterministic compatibility
        ↓
    optional AI #1 schema assistance
        ↓
    Python verification
        ↓
    preprocessing
        ↓
    summary / quality analysis
        ↓
    deterministic visualizations
        ↓
    optional AI #2 recommendations
        ↓
    final API response

This module contains NO business logic.

It only combines already-computed results produced by the respective
pipeline services.

Architecture rules:

    - Validation remains independent.
    - Compatibility remains independent.
    - AI #1 remains advisory and verified.
    - Preprocessing remains independent.
    - Summary remains independent.
    - Visualization remains independent and deterministic.
    - AI #2 remains advisory and non-mutating.
    - Visualization failure must not corrupt ingestion results.
    - AI #2 failure must not corrupt ingestion results.
"""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.compatibility import CompatibilityResult
from app.schemas.preprocessing import PreprocessingResult
from app.schemas.recommendation import RecommendationResult
from app.schemas.summary import SummaryResult
from app.schemas.validation import DatasetValidationResult
from app.schemas.visualization import VisualizationResult


# ============================================================================
# BASE INGESTION RESPONSE
# ============================================================================


class IngestionResponseBase(BaseModel):
    """
    Shared fields for AquaLink ingestion API responses.

    All successful and failed ingestion responses expose a common status
    and human-readable message.
    """

    model_config = ConfigDict(
        extra="forbid",
    )

    status: str = Field(
        ...,
        description="Overall outcome status of the API operation.",
        examples=["completed"],
    )

    message: str = Field(
        ...,
        description="Human-readable description of the operation outcome.",
        examples=[
            "Dataset completed the ingestion pipeline successfully."
        ],
    )


# ============================================================================
# COMPLETE DATASET INGESTION RESPONSE
# ============================================================================


class DatasetUploadResponse(IngestionResponseBase):
    """
    Complete response returned after dataset ingestion.

    The response exposes the result of every major pipeline stage:

        1. Validation
        2. Module-aware compatibility
        3. Preprocessing
        4. Summary / quality analysis
        5. Deterministic visualizations
        6. AI #2 researcher recommendations

    AI #1 is intentionally not exposed as a separate top-level response
    object because its accepted mappings are already incorporated into the
    final compatibility_result.

    The response schema does not calculate or modify any stage result.
    """

    filename: str = Field(
        ...,
        description="Original filename of the uploaded dataset.",
        examples=["coral_survey_2026.csv"],
    )

    # ------------------------------------------------------------------------
    # Stage 1 — Validation
    # ------------------------------------------------------------------------

    validation_result: DatasetValidationResult = Field(
        ...,
        description=(
            "Structural validation result produced by validation_service."
        ),
    )

    # ------------------------------------------------------------------------
    # Stage 2 — Compatibility
    # ------------------------------------------------------------------------

    compatibility_result: CompatibilityResult = Field(
        ...,
        description=(
            "Final module-aware compatibility result produced by "
            "compatibility_service after deterministic matching and any "
            "safely verified AI #1 mappings."
        ),
    )

    # ------------------------------------------------------------------------
    # Stage 3 — Preprocessing
    # ------------------------------------------------------------------------

    preprocessing_result: PreprocessingResult = Field(
        ...,
        description=(
            "Dataset preprocessing result produced by preprocessing_service."
        ),
    )

    # ------------------------------------------------------------------------
    # Stage 4 — Summary / Quality
    # ------------------------------------------------------------------------

    summary_result: SummaryResult = Field(
        ...,
        description=(
            "Final dataset summary and quality-analysis result produced "
            "by summary_service."
        ),
    )

    # ------------------------------------------------------------------------
    # Stage 5 — Deterministic Visualizations
    # ------------------------------------------------------------------------

    visualization_result: VisualizationResult = Field(
        ...,
        description=(
            "Visualization result containing up to three useful plots "
            "generated only for compatible AquaLink modules."
        ),
    )

    # ------------------------------------------------------------------------
    # Stage 6 — AI #2 Recommendations
    # ------------------------------------------------------------------------

    recommendation_result: RecommendationResult = Field(
        ...,
        description=(
            "Researcher-facing recommendations generated from completed "
            "pipeline evidence by the advisory recommendation service."
        ),
    )


# ============================================================================
# ERROR RESPONSE
# ============================================================================


class ErrorResponse(IngestionResponseBase):
    """
    Structured error response for AquaLink API failures.

    Error responses identify:

        - the pipeline stage;
        - a stable machine-readable error code;
        - a human-readable message;
        - optional technical details.

    Unexpected internal errors should normally omit technical details to
    avoid leaking implementation information to API consumers.
    """

    status: str = Field(
        ...,
        description="Failure status.",
        examples=["failed"],
    )

    stage: str = Field(
        ...,
        description="Pipeline stage where the failure occurred.",
        examples=[
            "upload",
            "validation",
            "compatibility",
            "preprocessing",
            "summary",
            "visualization",
            "recommendation",
            "pipeline",
        ],
    )

    error_code: str = Field(
        ...,
        description="Stable machine-readable identifier for the failure.",
        examples=["DATASET_READ_ERROR"],
    )

    details: str | None = Field(
        default=None,
        description=(
            "Optional technical details associated with the failure. "
            "Sensitive implementation details should not be exposed."
        ),
        examples=["Failed to read dataset: ..."],
    )