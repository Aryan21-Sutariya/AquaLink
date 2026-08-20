"""
Preprocessing schemas.

Data models representing the output of the preprocessing stage.

These models contain no preprocessing business logic.

They describe metadata produced by preprocessing_service, including:

    - compatibility-approved column-name standardization
    - string-value cleaning
    - exact duplicate-row removal
    - completely empty-row removal
    - completely empty-column removal
    - safe datatype conversion
    - conservative missing-value handling

The preprocessing service performs the actual transformations.

These schemas exist only as the shared data contract between:

    compatibility_service
            ↓
    preprocessing_service
            ↓
    summary_service
            ↓
    API response
"""

from pydantic import BaseModel, Field


# ============================================================================
# COLUMN PREPROCESSING RESULT
# ============================================================================


class ColumnPreprocessingResult(BaseModel):
    """
    Preprocessing outcome for a single final dataset column.

    `column_name` represents the column name after compatibility-approved
    standardization and preprocessing.
    """

    column_name: str = Field(
        ...,
        description=(
            "Name of the column after compatibility-approved "
            "standardization and preprocessing."
        ),
    )

    original_data_type: str = Field(
        ...,
        description=(
            "Pandas data type of the column before datatype conversion."
        ),
    )

    final_data_type: str = Field(
        ...,
        description=(
            "Pandas data type of the column after preprocessing."
        ),
    )

    original_missing_values: int = Field(
        ...,
        ge=0,
        description=(
            "Number of missing values present before preprocessing."
        ),
    )

    missing_values_handled: int = Field(
        ...,
        ge=0,
        description=(
            "Number of missing values handled by safe preprocessing."
        ),
    )

    remaining_missing_values: int = Field(
        ...,
        ge=0,
        description=(
            "Number of missing values remaining after preprocessing. "
            "Missing values may intentionally remain when safe "
            "imputation is not appropriate."
        ),
    )

    applied_transformations: list[str] = Field(
        default_factory=list,
        description=(
            "Transformations applied to this column, "
            "in execution order."
        ),
    )


# ============================================================================
# DATASET PREPROCESSING RESULT
# ============================================================================


class PreprocessingResult(BaseModel):
    """
    Complete preprocessing result for one dataset.

    Provides dataset-level preprocessing statistics together with
    per-column transformation metadata.

    This result is consumed by summary_service and returned through
    DatasetUploadResponse.
    """

    filename: str = Field(
        ...,
        description="Name of the preprocessed dataset.",
    )

    preprocessing_completed: bool = Field(
        ...,
        description=(
            "Whether preprocessing completed successfully."
        ),
    )

    rows_before: int = Field(
        ...,
        ge=0,
        description=(
            "Number of rows before preprocessing."
        ),
    )

    rows_after: int = Field(
        ...,
        ge=0,
        description=(
            "Number of rows after preprocessing."
        ),
    )

    columns_before: int = Field(
        ...,
        ge=0,
        description=(
            "Number of columns before preprocessing."
        ),
    )

    columns_after: int = Field(
        ...,
        ge=0,
        description=(
            "Number of columns after preprocessing."
        ),
    )

    duplicate_rows_removed: int = Field(
        ...,
        ge=0,
        description=(
            "Number of exact duplicate rows removed."
        ),
    )

    empty_rows_removed: int = Field(
        ...,
        ge=0,
        description=(
            "Number of completely empty rows removed."
        ),
    )

    empty_columns_removed: int = Field(
        ...,
        ge=0,
        description=(
            "Number of completely empty columns removed."
        ),
    )

    columns_modified: int = Field(
        ...,
        ge=0,
        description=(
            "Number of final columns that underwent one or more "
            "preprocessing transformations."
        ),
    )

    columns_processed: list[
        ColumnPreprocessingResult
    ] = Field(
        default_factory=list,
        description=(
            "Per-column preprocessing results in final dataset order."
        ),
    )

    preprocessing_steps: list[str] = Field(
        default_factory=list,
        description=(
            "Preprocessing steps applied to the dataset, "
            "in execution order."
        ),
    )