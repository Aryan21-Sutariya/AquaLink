"""
AquaLink summary and quality-analysis service.

Generates the final deterministic researcher-facing summary after the
dataset has been:

    uploaded
        ↓
    validated
        ↓
    compatibility evaluated
        ↓
    optional AI #1 schema assistance
        ↓
    preprocessed
        ↓
    summary / quality analysis

This service does NOT:

    - read files
    - re-read datasets
    - perform compatibility matching
    - perform AI schema matching
    - re-preprocess the dataset
    - modify the DataFrame
    - independently detect AquaLink modules
    - generate AI recommendations

Its responsibility is to summarize already-computed pipeline evidence.

IMPORTANT ARCHITECTURE:

    summary_service
        = deterministic facts + quality assessment

    recommendation_service
        = AI #2 researcher recommendations

Therefore:

    SummaryResult.generated_recommendations

remains available for backward compatibility, but these are deterministic
issue-based guidance strings. The authoritative intelligent recommendations
are returned separately through RecommendationResult.
"""

from __future__ import annotations

from typing import Literal

import pandas as pd

from app.core import constants
from app.core.constants import (
    DATASET_SIZE_THRESHOLD_MEDIUM,
    DATASET_SIZE_THRESHOLD_SMALL,
    QUALITY_SCORE_THRESHOLD_ACCEPTABLE,
    QUALITY_SCORE_THRESHOLD_EXCELLENT,
    QUALITY_SCORE_THRESHOLD_GOOD,
    DatasetSizeCategory,
    QualityScoreLevel,
)

from app.schemas.compatibility import CompatibilityResult
from app.schemas.preprocessing import PreprocessingResult
from app.schemas.summary import (
    DatasetOverview,
    QualityIssue,
    SummaryResult,
)
from app.schemas.validation import DatasetValidationResult


# ============================================================================
# QUALITY CONFIGURATION
# ============================================================================

# ---------------------------------------------------------------------------
# Missing-value severity thresholds
# ---------------------------------------------------------------------------
#
# These thresholds are based on the percentage of all original dataset cells
# that were missing.
#
# IMPORTANT:
#
# Severity describes the observed problem. It is NOT a statistical claim
# about MCAR/MAR/NMAR.
#

_HIGH_MISSING_VALUE_RATIO = 0.20
_MODERATE_MISSING_VALUE_RATIO = 0.05


# ---------------------------------------------------------------------------
# Duplicate-row severity thresholds
# ---------------------------------------------------------------------------

_HIGH_DUPLICATE_ROW_RATIO = 0.10
_MODERATE_DUPLICATE_ROW_RATIO = 0.02


# ---------------------------------------------------------------------------
# Module-coverage issue thresholds
# ---------------------------------------------------------------------------

_LOW_COMPATIBILITY_THRESHOLD = 0.75
_CRITICAL_COMPATIBILITY_THRESHOLD = 0.50


# ============================================================================
# QUALITY SCORE WEIGHTS
# ============================================================================
#
# The quality score is intentionally NOT based on one universal schema.
#
# Components:
#
#     completeness      = 50%
#     row retention     = 20%
#     processing        = 15%
#     module readiness  = 15%
#
# Why:
#
# 1. Completeness is the strongest direct quality signal.
# 2. Retention captures how much data preprocessing removed.
# 3. Processing cleanliness captures duplicate/empty-row/empty-column
#    removal without treating harmless cleaning as catastrophic.
# 4. Module readiness tells the researcher how broadly the dataset can
#    currently be used within AquaLink.
#
# Unknown columns are NOT directly treated as data-quality failures.
# They are separately reported for schema review because an unknown field
# may be scientifically valid even if AquaLink does not understand it yet.
#
# Total:
#
#     50 + 20 + 15 + 15 = 100
#

_COMPLETENESS_SCORE_WEIGHT = 50.0
_RETENTION_SCORE_WEIGHT = 20.0
_PROCESSING_SCORE_WEIGHT = 15.0
_MODULE_READINESS_SCORE_WEIGHT = 15.0


# ============================================================================
# PROCESSING SCORE CONFIGURATION
# ============================================================================

# Maximum normalized penalty for duplicate rows, empty rows, and empty
# columns. This is intentionally bounded so normal cleaning does not
# destroy the quality score.

_DUPLICATE_PROCESSING_PENALTY_WEIGHT = 0.60
_EMPTY_ROW_PROCESSING_PENALTY_WEIGHT = 0.20
_EMPTY_COLUMN_PROCESSING_PENALTY_WEIGHT = 0.20


# ============================================================================
# SEVERITY TYPES
# ============================================================================

_Severity = Literal[
    "high",
    "medium",
    "low",
]

_SEVERITY_HIGH: _Severity = "high"
_SEVERITY_MEDIUM: _Severity = "medium"
_SEVERITY_LOW: _Severity = "low"


# ============================================================================
# ISSUE TYPE CONSTANTS
# ============================================================================

_ISSUE_TYPE_MISSING_VALUES = "Missing Values"

_ISSUE_TYPE_DUPLICATE_ROWS = "Duplicate Rows"

_ISSUE_TYPE_MISSING_REQUIRED_COLUMNS = (
    "Missing Module Requirements"
)

_ISSUE_TYPE_UNKNOWN_COLUMNS = "Unknown Columns"

_ISSUE_TYPE_LOW_COMPATIBILITY = "Low Module Coverage"

_ISSUE_TYPE_LOW_QUALITY_SCORE = "Low Quality Score"


# ============================================================================
# DETERMINISTIC RESEARCHER GUIDANCE
# ============================================================================
#
# These are NOT AI recommendations.
#
# AI #2 separately generates dataset-specific recommendations using:
#
#     validation
#     compatibility
#     preprocessing
#     summary
#     visualizations
#
# These strings are intentionally concise and stable for backward
# compatibility with the existing SummaryResult schema.
#

_RECOMMENDATION_BY_ISSUE_TYPE: dict[str, str] = {

    _ISSUE_TYPE_MISSING_VALUES: (
        "Review the columns with remaining missing observations and "
        "determine whether the affected records can be recovered, excluded "
        "for specific analyses, or handled using a scientifically justified "
        "method."
    ),

    _ISSUE_TYPE_DUPLICATE_ROWS: (
        "Review the source collection or export process to determine why "
        "duplicate records occurred and prevent repeated records in future "
        "dataset submissions."
    ),

    _ISSUE_TYPE_MISSING_REQUIRED_COLUMNS: (
        "Review the unavailable AquaLink module requirements and add or "
        "correctly map the relevant schema fields when those modules are "
        "needed for downstream research."
    ),

    _ISSUE_TYPE_UNKNOWN_COLUMNS: (
        "Review unrecognized columns and document their scientific meaning "
        "and units. Map them to AquaLink fields only when the mapping is "
        "unambiguous."
    ),

    _ISSUE_TYPE_LOW_COMPATIBILITY: (
        "Add or correctly map the schema fields required by additional "
        "AquaLink modules if broader downstream analysis is required."
    ),

    _ISSUE_TYPE_LOW_QUALITY_SCORE: (
        "Address the highest-impact quality issues identified in the "
        "summary before relying on the dataset for sensitive downstream "
        "analysis or predictive modeling."
    ),
}


_DEFAULT_RECOMMENDATION = (
    "The dataset completed the deterministic ingestion checks successfully "
    "and is ready for the AquaLink modules supported by its detected schema."
)


# ============================================================================
# GENERIC HELPERS
# ============================================================================


def _safe_ratio(
    numerator: float,
    denominator: float,
    default: float = 0.0,
) -> float:
    """
    Safely calculate numerator / denominator.

    Returns:
        default when denominator is zero.
    """

    if denominator == 0:
        return default

    return numerator / denominator


def _clamp(
    value: float,
    minimum: float = 0.0,
    maximum: float = 1.0,
) -> float:
    """
    Clamp a numeric value into a bounded range.
    """

    return max(
        minimum,
        min(
            maximum,
            value,
        ),
    )


def _classify_ratio_severity(
    ratio: float,
    high_threshold: float,
    moderate_threshold: float,
) -> _Severity:
    """
    Convert a proportion into a researcher-facing severity level.
    """

    if ratio >= high_threshold:
        return _SEVERITY_HIGH

    if ratio >= moderate_threshold:
        return _SEVERITY_MEDIUM

    return _SEVERITY_LOW


# ============================================================================
# MISSINGNESS METRICS
# ============================================================================


def _calculate_original_missing_cells(
    validation_result: DatasetValidationResult,
) -> int:
    """
    Calculate the total number of missing cells in the original dataset.
    """

    return sum(
        max(
            int(column.missing_count),
            0,
        )
        for column in validation_result.columns
    )


def _calculate_original_missing_ratio(
    validation_result: DatasetValidationResult,
) -> float:
    """
    Calculate original dataset-wide missing-cell ratio.
    """

    total_cells = (
        validation_result.total_rows
        * validation_result.total_columns
    )

    if total_cells <= 0:
        return 0.0

    total_missing = (
        _calculate_original_missing_cells(
            validation_result
        )
    )

    return _clamp(
        _safe_ratio(
            total_missing,
            total_cells,
        )
    )


def _calculate_remaining_missing_cells(
    preprocessing_result: PreprocessingResult,
) -> int:
    """
    Calculate missing cells remaining after preprocessing.

    The preprocessing metadata is the authoritative source here because
    values may have been imputed or transformed during preprocessing.
    """

    remaining_missing = 0

    for column in preprocessing_result.columns_processed:

        remaining_missing += max(
            int(
                column.remaining_missing_values
            ),
            0,
        )

    return remaining_missing


def _calculate_remaining_missing_ratio(
    preprocessing_result: PreprocessingResult,
) -> float:
    """
    Calculate the fraction of final dataset cells that remain missing.
    """

    final_rows = (
        preprocessing_result.rows_after
    )

    final_columns = (
        preprocessing_result.columns_after
    )

    total_final_cells = (
        final_rows
        * final_columns
    )

    if total_final_cells <= 0:
        return 0.0

    remaining_missing = (
        _calculate_remaining_missing_cells(
            preprocessing_result
        )
    )

    return _clamp(
        _safe_ratio(
            remaining_missing,
            total_final_cells,
        )
    )


# ============================================================================
# QUALITY SCORE COMPONENTS
# ============================================================================


def _calculate_completeness_ratio(
    preprocessing_result: PreprocessingResult,
) -> float:
    """
    Calculate final dataset completeness.

    Unlike the old implementation, this does NOT treat the presence of
    imputation as a quality penalty by itself.

    Instead:

        completeness =
            1 - remaining_missing_cells / final_total_cells

    This is the more defensible metric for the completed pipeline because
    it measures how much missingness remains in the final processed data.
    """

    remaining_missing_ratio = (
        _calculate_remaining_missing_ratio(
            preprocessing_result
        )
    )

    return _clamp(
        1.0
        - remaining_missing_ratio
    )


def _calculate_retention_ratio(
    preprocessing_result: PreprocessingResult,
) -> float:
    """
    Calculate the fraction of input rows retained.
    """

    return _clamp(
        _safe_ratio(
            preprocessing_result.rows_after,
            preprocessing_result.rows_before,
            default=1.0,
        )
    )


def _calculate_processing_quality_ratio(
    preprocessing_result: PreprocessingResult,
) -> float:
    """
    Estimate processing cleanliness from destructive preprocessing actions.

    Duplicate rows, empty rows, and empty columns are treated separately.

    This is intentionally a bounded component and is NOT presented as a
    scientific validity score.
    """

    rows_before = max(
        preprocessing_result.rows_before,
        1,
    )

    columns_before = max(
        preprocessing_result.columns_before,
        1,
    )

    duplicate_ratio = _clamp(
        _safe_ratio(
            preprocessing_result.duplicate_rows_removed,
            rows_before,
        )
    )

    empty_row_ratio = _clamp(
        _safe_ratio(
            preprocessing_result.empty_rows_removed,
            rows_before,
        )
    )

    empty_column_ratio = _clamp(
        _safe_ratio(
            preprocessing_result.empty_columns_removed,
            columns_before,
        )
    )

    penalty = (
        duplicate_ratio
        * _DUPLICATE_PROCESSING_PENALTY_WEIGHT
    ) + (
        empty_row_ratio
        * _EMPTY_ROW_PROCESSING_PENALTY_WEIGHT
    ) + (
        empty_column_ratio
        * _EMPTY_COLUMN_PROCESSING_PENALTY_WEIGHT
    )

    return _clamp(
        1.0 - penalty
    )


def _calculate_module_readiness_ratio(
    compatibility_result: CompatibilityResult,
) -> float:
    """
    Return module coverage as a bounded readiness component.

    This does NOT mean that module coverage is a scientific quality
    measure. It reflects how broadly the dataset can currently be used
    inside AquaLink.
    """

    return _clamp(
        compatibility_result.compatibility_score
    )


def _calculate_quality_score(
    validation_result: DatasetValidationResult,
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
) -> float:
    """
    Calculate the final deterministic quality/readiness score.

    Formula:

        completeness     × 50
        retention        × 20
        processing       × 15
        module readiness × 15

    The score is intentionally based on measurable pipeline evidence.

    Important:
        The resulting number should be interpreted as an AquaLink
        ingestion-quality/readiness score, not as proof that the scientific
        dataset is scientifically valid.
    """

    completeness = (
        _calculate_completeness_ratio(
            preprocessing_result
        )
    )

    retention = (
        _calculate_retention_ratio(
            preprocessing_result
        )
    )

    processing_quality = (
        _calculate_processing_quality_ratio(
            preprocessing_result
        )
    )

    module_readiness = (
        _calculate_module_readiness_ratio(
            compatibility_result
        )
    )

    score = (
        completeness
        * _COMPLETENESS_SCORE_WEIGHT
    ) + (
        retention
        * _RETENTION_SCORE_WEIGHT
    ) + (
        processing_quality
        * _PROCESSING_SCORE_WEIGHT
    ) + (
        module_readiness
        * _MODULE_READINESS_SCORE_WEIGHT
    )

    # If structural validation explicitly failed, do not allow the
    # quality score to suggest a successful dataset.
    if not validation_result.is_valid:
        score = min(
            score,
            QUALITY_SCORE_THRESHOLD_ACCEPTABLE - 0.01,
        )

    return round(
        _clamp(
            score,
            0.0,
            100.0,
        ),
        2,
    )


# ============================================================================
# QUALITY LEVEL
# ============================================================================


def _determine_quality_level(
    quality_score: float,
) -> str:
    """
    Convert the deterministic score into a quality tier.
    """

    if (
        quality_score
        >= QUALITY_SCORE_THRESHOLD_EXCELLENT
    ):
        return QualityScoreLevel.EXCELLENT.value

    if (
        quality_score
        >= QUALITY_SCORE_THRESHOLD_GOOD
    ):
        return QualityScoreLevel.GOOD.value

    if (
        quality_score
        >= QUALITY_SCORE_THRESHOLD_ACCEPTABLE
    ):
        return QualityScoreLevel.ACCEPTABLE.value

    return QualityScoreLevel.POOR.value


# ============================================================================
# DATASET SIZE
# ============================================================================


def _determine_dataset_size(
    final_rows: int,
) -> str:
    """
    Determine final dataset-size category from row count.
    """

    if (
        final_rows
        <= DATASET_SIZE_THRESHOLD_SMALL
    ):
        return DatasetSizeCategory.SMALL.value

    if (
        final_rows
        <= DATASET_SIZE_THRESHOLD_MEDIUM
    ):
        return DatasetSizeCategory.MEDIUM.value

    return DatasetSizeCategory.LARGE.value


# ============================================================================
# DATASET OVERVIEW
# ============================================================================


def _build_dataset_overview(
    filename: str,
    final_rows: int,
    final_columns: int,
    dataset_size_category: str,
    quality_score: float,
    quality_level: str,
) -> DatasetOverview:
    """
    Assemble the researcher-facing dataset overview.
    """

    return DatasetOverview(
        filename=filename,
        final_rows=final_rows,
        final_columns=final_columns,
        dataset_size_category=(
            dataset_size_category
        ),
        quality_score=round(
            quality_score,
            2,
        ),
        quality_level=quality_level,
    )


# ============================================================================
# QUALITY ISSUE — MISSING VALUES
# ============================================================================


def _build_missing_values_issue(
    validation_result: DatasetValidationResult,
    preprocessing_result: PreprocessingResult,
) -> QualityIssue | None:
    """
    Build a missing-value issue using both original and remaining missingness.

    This is important for the researcher because:

        original missingness
                ↓
        preprocessing
                ↓
        remaining missingness

    tells a much more useful story than original missingness alone.
    """

    original_missing_cells = (
        _calculate_original_missing_cells(
            validation_result
        )
    )

    if original_missing_cells <= 0:
        return None

    original_ratio = (
        _calculate_original_missing_ratio(
            validation_result
        )
    )

    remaining_missing_cells = (
        _calculate_remaining_missing_cells(
            preprocessing_result
        )
    )

    remaining_ratio = (
        _calculate_remaining_missing_ratio(
            preprocessing_result
        )
    )

    affected_columns = sum(
        1
        for column in validation_result.columns
        if column.has_missing_values
    )

    severity = _classify_ratio_severity(
        remaining_ratio
        if remaining_missing_cells > 0
        else original_ratio,
        _HIGH_MISSING_VALUE_RATIO,
        _MODERATE_MISSING_VALUE_RATIO,
    )

    if remaining_missing_cells > 0:

        description = (
            f"The original dataset contained "
            f"{original_missing_cells:,} missing value(s) "
            f"across {affected_columns} column(s), "
            f"representing {original_ratio:.2%} of original cells. "
            f"After preprocessing, "
            f"{remaining_missing_cells:,} missing value(s) "
            f"remain in the final dataset "
            f"({remaining_ratio:.2%} of final cells)."
        )

    else:

        description = (
            f"The original dataset contained "
            f"{original_missing_cells:,} missing value(s) "
            f"across {affected_columns} column(s), "
            f"representing {original_ratio:.2%} of original cells. "
            "No missing values remain in the final processed dataset "
            "for fields tracked by the preprocessing metadata."
        )

    return QualityIssue(
        issue_type=_ISSUE_TYPE_MISSING_VALUES,
        severity=severity,
        description=description,
    )


# ============================================================================
# QUALITY ISSUE — DUPLICATE ROWS
# ============================================================================


def _build_duplicate_rows_issue(
    preprocessing_result: PreprocessingResult,
) -> QualityIssue | None:
    """
    Build a duplicate-row issue when duplicates were removed.
    """

    duplicate_rows = (
        preprocessing_result.duplicate_rows_removed
    )

    if duplicate_rows <= 0:
        return None

    duplicate_ratio = _safe_ratio(
        duplicate_rows,
        preprocessing_result.rows_before,
    )

    severity = _classify_ratio_severity(
        duplicate_ratio,
        _HIGH_DUPLICATE_ROW_RATIO,
        _MODERATE_DUPLICATE_ROW_RATIO,
    )

    return QualityIssue(
        issue_type=_ISSUE_TYPE_DUPLICATE_ROWS,
        severity=severity,
        description=(
            f"{duplicate_rows:,} duplicate row(s) "
            f"were detected and removed during preprocessing, "
            f"representing {duplicate_ratio:.2%} of the original rows."
        ),
    )


# ============================================================================
# QUALITY ISSUE — MODULE REQUIREMENTS
# ============================================================================


def _build_missing_module_requirements_issue(
    compatibility_result: CompatibilityResult,
) -> QualityIssue | None:
    """
    Report unavailable AquaLink modules without treating them as global
    dataset invalidity.
    """

    if not compatibility_result.missing_modules:
        return None

    missing_module_names = [
        constants.MODULE_DISPLAY_NAMES.get(
            module,
            module,
        )
        for module in compatibility_result.missing_modules
    ]

    if not missing_module_names:
        return None

    severity = (
        _SEVERITY_HIGH
        if not compatibility_result.available_modules
        else _SEVERITY_LOW
    )

    return QualityIssue(
        issue_type=(
            _ISSUE_TYPE_MISSING_REQUIRED_COLUMNS
        ),
        severity=severity,
        description=(
            "The following AquaLink module(s) are unavailable because "
            "their schema requirements were not detected: "
            + ", ".join(
                missing_module_names
            )
            + "."
        ),
    )


# ============================================================================
# QUALITY ISSUE — UNKNOWN COLUMNS
# ============================================================================


def _build_unknown_columns_issue(
    compatibility_result: CompatibilityResult,
) -> QualityIssue | None:
    """
    Report unrecognized columns for schema review.

    Unknown columns are NOT automatically treated as poor data quality
    because a scientifically valid field may simply not belong to the
    current AquaLink canonical schema.
    """

    if not compatibility_result.unknown_columns:
        return None

    unknown_columns = (
        compatibility_result.unknown_columns
    )

    preview = unknown_columns[:10]

    preview_text = ", ".join(
        preview
    )

    if len(
        unknown_columns
    ) > 10:

        preview_text += (
            f", and {len(unknown_columns) - 10} more"
        )

    return QualityIssue(
        issue_type=_ISSUE_TYPE_UNKNOWN_COLUMNS,
        severity=_SEVERITY_LOW,
        description=(
            f"The dataset contains "
            f"{len(unknown_columns)} unrecognized "
            f"column(s): {preview_text}."
        ),
    )


# ============================================================================
# QUALITY ISSUE — LOW MODULE COVERAGE
# ============================================================================


def _build_low_compatibility_issue(
    compatibility_result: CompatibilityResult,
) -> QualityIssue | None:
    """
    Report low AquaLink module coverage.
    """

    compatibility_score = _clamp(
        compatibility_result.compatibility_score
    )

    if (
        compatibility_score
        >= _LOW_COMPATIBILITY_THRESHOLD
    ):
        return None

    available_count = len(
        compatibility_result.available_modules
    )

    total_count = len(
        constants.ALL_AQUALINK_MODULES
    )

    if (
        compatibility_score
        < _CRITICAL_COMPATIBILITY_THRESHOLD
    ):
        severity = _SEVERITY_HIGH
    else:
        severity = _SEVERITY_MEDIUM

    return QualityIssue(
        issue_type=_ISSUE_TYPE_LOW_COMPATIBILITY,
        severity=severity,
        description=(
            f"The dataset currently supports "
            f"{available_count} of {total_count} "
            f"AquaLink module(s), resulting in "
            f"{compatibility_score:.0%} module coverage."
        ),
    )


# ============================================================================
# QUALITY ISSUE — LOW QUALITY SCORE
# ============================================================================


def _build_low_quality_score_issue(
    quality_score: float,
) -> QualityIssue | None:
    """
    Add an issue when the overall deterministic score is below acceptable.
    """

    if (
        quality_score
        >= QUALITY_SCORE_THRESHOLD_ACCEPTABLE
    ):
        return None

    return QualityIssue(
        issue_type=_ISSUE_TYPE_LOW_QUALITY_SCORE,
        severity=_SEVERITY_HIGH,
        description=(
            f"The AquaLink ingestion-quality score is "
            f"{quality_score:.1f}, below the acceptable threshold of "
            f"{QUALITY_SCORE_THRESHOLD_ACCEPTABLE:.1f}."
        ),
    )


# ============================================================================
# BUILD QUALITY ISSUES
# ============================================================================


def _build_quality_issues(
    validation_result: DatasetValidationResult,
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
    quality_score: float,
) -> list[QualityIssue]:
    """
    Build all deterministic researcher-facing quality issues.
    """

    candidates = (
        _build_missing_values_issue(
            validation_result=validation_result,
            preprocessing_result=preprocessing_result,
        ),
        _build_duplicate_rows_issue(
            preprocessing_result=preprocessing_result,
        ),
        _build_missing_module_requirements_issue(
            compatibility_result=compatibility_result,
        ),
        _build_unknown_columns_issue(
            compatibility_result=compatibility_result,
        ),
        _build_low_compatibility_issue(
            compatibility_result=compatibility_result,
        ),
        _build_low_quality_score_issue(
            quality_score=quality_score,
        ),
    )

    return [
        issue
        for issue in candidates
        if issue is not None
    ]


# ============================================================================
# DETERMINISTIC GUIDANCE
# ============================================================================


def _build_recommendations(
    quality_issues: list[QualityIssue],
) -> list[str]:
    """
    Build concise deterministic guidance from detected issues.

    These are not AI recommendations. AI #2 is responsible for producing
    the final dataset-specific researcher recommendations.
    """

    recommendations: list[str] = []

    for issue in quality_issues:

        recommendation = (
            _RECOMMENDATION_BY_ISSUE_TYPE.get(
                issue.issue_type
            )
        )

        if (
            recommendation
            and recommendation not in recommendations
        ):
            recommendations.append(
                recommendation
            )

    if not recommendations:

        recommendations.append(
            _DEFAULT_RECOMMENDATION
        )

    return recommendations


# ============================================================================
# VALIDATION SUMMARY
# ============================================================================


def _build_validation_summary(
    validation_result: DatasetValidationResult,
) -> str:
    """
    Build the structural-validation summary.
    """

    filename = validation_result.filename

    total_rows = validation_result.total_rows

    total_columns = validation_result.total_columns

    if not validation_result.is_valid:

        return (
            f"Dataset '{filename}' did not clear structural validation. "
            f"The upload contained {total_rows:,} row(s) and "
            f"{total_columns:,} column(s), but at least one structural "
            "requirement required for the pipeline was not satisfied."
        )

    notes: list[str] = []

    if validation_result.duplicate_columns:

        notes.append(
            f"{len(validation_result.duplicate_columns)} duplicate "
            "column header(s)"
        )

    if validation_result.blank_columns:

        notes.append(
            f"{len(validation_result.blank_columns)} blank "
            "column header(s)"
        )

    if notes:

        return (
            f"Dataset '{filename}' successfully passed structural validation "
            f"with {total_rows:,} row(s) and {total_columns:,} column(s) "
            "inspected. Minor header-level structural concerns were detected: "
            + ", ".join(notes)
            + "."
        )

    return (
        f"Dataset '{filename}' successfully cleared structural validation, "
        f"with {total_rows:,} row(s) and {total_columns:,} column(s) "
        "inspected. No duplicate or blank column headers were detected."
    )


# ============================================================================
# COMPATIBILITY SUMMARY
# ============================================================================


def _build_compatibility_summary(
    compatibility_result: CompatibilityResult,
) -> str:
    """
    Build the module-aware compatibility summary.
    """

    available_modules = (
        compatibility_result.available_modules
    )

    missing_modules = (
        compatibility_result.missing_modules
    )

    total_modules = len(
        constants.ALL_AQUALINK_MODULES
    )

    available_names = [
        constants.MODULE_DISPLAY_NAMES.get(
            module,
            module,
        )
        for module in available_modules
    ]

    missing_names = [
        constants.MODULE_DISPLAY_NAMES.get(
            module,
            module,
        )
        for module in missing_modules
    ]

    if available_names:

        available_text = (
            ", ".join(
                available_names
            )
        )

        supported_text = (
            f"Available module(s): {available_text}."
        )

    else:

        supported_text = (
            "No AquaLink modules are currently "
            "available from the detected schema."
        )

    if missing_names:

        missing_text = (
            "Unavailable module(s): "
            + ", ".join(
                missing_names
            )
            + "."
        )

    else:

        missing_text = (
            "All AquaLink modules are available."
        )

    if compatibility_result.is_compatible:

        readiness_note = (
            "The dataset can proceed through preprocessing for "
            "the currently supported module(s)."
        )

    else:

        readiness_note = (
            "The dataset cannot proceed through downstream "
            "AquaLink processing because no supported module "
            "was detected."
        )

    return (
        f"Module compatibility review found "
        f"{len(available_modules)} of {total_modules} "
        f"AquaLink module(s) available, resulting in "
        f"{compatibility_result.compatibility_score:.0%} "
        f"module coverage. "
        f"{supported_text} "
        f"{missing_text} "
        f"{compatibility_result.recommendation} "
        f"{readiness_note}"
    )


# ============================================================================
# PREPROCESSING SUMMARY
# ============================================================================


def _build_preprocessing_summary(
    preprocessing_result: PreprocessingResult,
) -> str:
    """
    Build the deterministic preprocessing summary.
    """

    rows_before = (
        preprocessing_result.rows_before
    )

    rows_after = (
        preprocessing_result.rows_after
    )

    columns_before = (
        preprocessing_result.columns_before
    )

    columns_after = (
        preprocessing_result.columns_after
    )

    duplicates_removed = (
        preprocessing_result.duplicate_rows_removed
    )

    empty_rows_removed = (
        preprocessing_result.empty_rows_removed
    )

    empty_columns_removed = (
        preprocessing_result.empty_columns_removed
    )

    columns_modified = (
        preprocessing_result.columns_modified
    )

    remaining_missing = (
        _calculate_remaining_missing_cells(
            preprocessing_result
        )
    )

    if remaining_missing:

        remaining_missing_note = (
            f" {remaining_missing:,} missing value(s) remain "
            "in the processed dataset."
        )

    else:

        remaining_missing_note = (
            " No missing values remain in fields tracked by "
            "the preprocessing metadata."
        )

    return (
        "Preprocessing completed successfully, transforming the dataset "
        f"from {rows_before:,} row(s) and {columns_before:,} column(s) "
        f"to {rows_after:,} row(s) and {columns_after:,} column(s). "
        f"{duplicates_removed:,} duplicate row(s), "
        f"{empty_rows_removed:,} empty row(s), and "
        f"{empty_columns_removed:,} empty column(s) were removed. "
        f"{columns_modified:,} column(s) underwent one or more "
        f"preprocessing transformations."
        f"{remaining_missing_note}"
    )


# ============================================================================
# OVERALL SUMMARY
# ============================================================================


def _build_overall_summary(
    dataset_overview: DatasetOverview,
    compatibility_result: CompatibilityResult,
    quality_issues: list[QualityIssue],
) -> str:
    """
    Build the final researcher-facing high-level summary.
    """

    if quality_issues:

        issue_note = (
            f"{len(quality_issues)} quality issue(s) were identified "
            "during processing and are detailed below."
        )

    else:

        issue_note = (
            "No quality issues were identified during processing."
        )

    quality_level = (
        dataset_overview.quality_level
    )

    if (
        quality_level
        == QualityScoreLevel.POOR.value
    ):

        readiness_note = (
            "Review of the dataset is recommended before relying on "
            "it for downstream analytics."
        )

    elif compatibility_result.is_compatible:

        readiness_note = (
            "The dataset is suitable for the AquaLink modules supported "
            "by its detected schema."
        )

    else:

        readiness_note = (
            "No AquaLink downstream module is currently supported by "
            "the detected schema."
        )

    dataset_size_label = (
        dataset_overview.dataset_size_category.lower()
    )

    quality_level_label = (
        quality_level.lower()
    )

    available_module_names = [
        constants.MODULE_DISPLAY_NAMES.get(
            module,
            module,
        )
        for module in compatibility_result.available_modules
    ]

    if available_module_names:

        module_note = (
            " Available AquaLink modules: "
            + ", ".join(
                available_module_names
            )
            + "."
        )

    else:

        module_note = (
            " No AquaLink modules are currently available."
        )

    return (
        f"Dataset '{dataset_overview.filename}' completed the "
        "ingestion pipeline successfully, producing a final output of "
        f"{dataset_overview.final_rows:,} row(s) and "
        f"{dataset_overview.final_columns:,} column(s), classified as a "
        f"{dataset_size_label}-sized dataset. It achieved an overall "
        f"AquaLink ingestion-quality score of "
        f"{dataset_overview.quality_score:.1f}, placing it in the "
        f"{quality_level_label} quality tier."
        f"{module_note} "
        f"{issue_note} "
        f"{readiness_note}"
    )


# ============================================================================
# PUBLIC ENTRY POINT
# ============================================================================


def generate_summary(
    dataframe: pd.DataFrame,
    validation_result: DatasetValidationResult,
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
) -> SummaryResult:
    """
    Generate the complete deterministic SummaryResult.

    The function consumes already-produced pipeline outputs and does not
    re-run any earlier processing stage.
    """

    # =========================================================================
    # 1. FINAL DATASET DIMENSIONS
    # =========================================================================

    final_rows = int(
        dataframe.shape[0]
    )

    final_columns = int(
        dataframe.shape[1]
    )

    # =========================================================================
    # 2. QUALITY SCORE
    # =========================================================================

    quality_score = _calculate_quality_score(
        validation_result=validation_result,
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
    )

    quality_level = _determine_quality_level(
        quality_score
    )

    # =========================================================================
    # 3. DATASET SIZE
    # =========================================================================

    dataset_size_category = _determine_dataset_size(
        final_rows
    )

    # =========================================================================
    # 4. DATASET OVERVIEW
    # =========================================================================

    dataset_overview = _build_dataset_overview(
        filename=validation_result.filename,
        final_rows=final_rows,
        final_columns=final_columns,
        dataset_size_category=dataset_size_category,
        quality_score=quality_score,
        quality_level=quality_level,
    )

    # =========================================================================
    # 5. QUALITY ISSUES
    # =========================================================================

    quality_issues = _build_quality_issues(
        validation_result=validation_result,
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
        quality_score=quality_score,
    )

    # =========================================================================
    # 6. DETERMINISTIC GUIDANCE
    # =========================================================================

    generated_recommendations = _build_recommendations(
        quality_issues
    )

    # =========================================================================
    # 7. FINAL RESULT
    # =========================================================================

    return SummaryResult(
        filename=validation_result.filename,
        processing_completed=True,

        dataset_overview=dataset_overview,

        quality_issues=quality_issues,

        validation_summary=(
            _build_validation_summary(
                validation_result
            )
        ),

        compatibility_summary=(
            _build_compatibility_summary(
                compatibility_result
            )
        ),

        preprocessing_summary=(
            _build_preprocessing_summary(
                preprocessing_result
            )
        ),

        overall_summary=(
            _build_overall_summary(
                dataset_overview=dataset_overview,
                compatibility_result=compatibility_result,
                quality_issues=quality_issues,
            )
        ),

        # Kept intentionally for backward compatibility.
        #
        # AI #2 recommendation_result is the authoritative intelligent
        # researcher guidance layer.
        generated_recommendations=(
            generated_recommendations
        ),
    )