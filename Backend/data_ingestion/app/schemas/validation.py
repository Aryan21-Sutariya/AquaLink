"""
Validation schemas.

Data models representing the output of the dataset validation stage.

These models contain no business logic. They act as a shared data contract
between:

    validation_service
          ↓
    compatibility_service
          ↓
    preprocessing_service
          ↓
    summary_service
          ↓
    quality analysis / module detection

The validation stage is responsible only for describing the structural
state of the uploaded dataset. Compatibility, preprocessing, quality
scoring, and module-specific analysis are handled by their respective
services.
"""

from pydantic import BaseModel, Field


# ============================================================================
# COLUMN VALIDATION RESULT
# ============================================================================


class ColumnValidationResult(BaseModel):
    """
    Validation result for a single dataset column.

    This model describes the structural characteristics detected during
    validation. It does not perform cleaning or transformation.
    """

    column_name: str = Field(
        ...,
        description="Original name of the dataset column.",
    )

    data_type: str = Field(
        ...,
        description="Data type detected for the column.",
    )

    missing_count: int = Field(
        ...,
        description="Number of missing values in the column.",
    )

    missing_percentage: float = Field(
        ...,
        description="Percentage of missing values in the column.",
    )

    has_missing_values: bool = Field(
        ...,
        description="Whether the column contains any missing values.",
    )


# ============================================================================
# DATASET VALIDATION RESULT
# ============================================================================


class DatasetValidationResult(BaseModel):
    """
    Validation result for an entire dataset.

    This model is the shared contract produced by the validation stage.

    A dataset is considered structurally valid when it can be read
    successfully and satisfies the validation service's basic structural
    requirements.

    This model intentionally does NOT contain:

        - compatibility information
        - preprocessing results
        - quality scores
        - statistical analysis
        - module availability
        - AI schema suggestions

    Those responsibilities belong to downstream services.

    Downstream consumers:

        compatibility_service
            Uses filename and validated column names.

        preprocessing_service
            Uses validation information to safely prepare the dataset.

        summary_service
            Uses dimensions and column-level information.

        quality analysis
            Uses missing-value and structural information.
    """

    filename: str = Field(
        ...,
        description="Name of the validated dataset file.",
    )

    total_rows: int = Field(
        ...,
        description="Total number of rows in the dataset.",
    )

    total_columns: int = Field(
        ...,
        description="Total number of columns in the dataset.",
    )

    is_valid: bool = Field(
        ...,
        description="Whether the dataset passed structural validation.",
    )

    duplicate_columns: list[str] = Field(
        default_factory=list,
        description=(
            "Names of columns that appear more than once."
        ),
    )

    blank_columns: list[str] = Field(
        default_factory=list,
        description=(
            "Column headers that are empty or contain only whitespace."
        ),
    )

    detected_file_type: str = Field(
        ...,
        description="File type detected while reading the dataset.",
    )

    columns: list[ColumnValidationResult] = Field(
        default_factory=list,
        description=(
            "Per-column validation results in the original dataset order."
        ),
    )