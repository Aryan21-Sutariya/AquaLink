"""
Compatibility schemas.

Data models representing the output of AquaLink's compatibility stage.

The compatibility stage determines:
    - how incoming columns map to canonical fields;
    - whether the dataset supports at least one AquaLink module;
    - which modules are available;
    - which modules are unavailable;
    - which canonical fields are present or missing.

No business logic is implemented in these schemas.
"""

from pydantic import BaseModel, Field


class DetectedColumn(BaseModel):
    """How a single dataset column was interpreted."""

    original_name: str = Field(
        ...,
        description="Original column name from the dataset.",
    )

    detected_as: str = Field(
        ...,
        description="Canonical semantic field assigned to the column.",
    )

    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence of the detected mapping.",
    )


class CompatibilityResult(BaseModel):
    """
    Complete compatibility result for an AquaLink dataset.

    A dataset is considered pipeline-compatible when at least one
    AquaLink downstream module can use the recognized schema.

    Module-specific compatibility is reported separately through:
        - available_modules
        - missing_modules
    """

    filename: str = Field(
        ...,
        description="Name of the dataset being evaluated.",
    )

    is_compatible: bool = Field(
        ...,
        description=(
            "Whether the dataset supports at least one AquaLink module."
        ),
    )

    compatibility_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description=(
            "Overall schema compatibility across AquaLink modules."
        ),
    )

    detected_columns: list[DetectedColumn] = Field(
        default_factory=list,
        description="Canonical interpretation of dataset columns.",
    )

    required_columns_found: list[str] = Field(
        default_factory=list,
        description=(
            "Canonical fields contributing to currently supported "
            "module requirements."
        ),
    )

    required_columns_missing: list[str] = Field(
        default_factory=list,
        description=(
            "Canonical fields required by currently evaluated module "
            "requirements that are not present."
        ),
    )

    optional_columns_found: list[str] = Field(
        default_factory=list,
        description="Recognized optional canonical fields.",
    )

    unknown_columns: list[str] = Field(
        default_factory=list,
        description="Dataset columns that could not be recognized.",
    )

    available_modules: list[str] = Field(
        default_factory=list,
        description=(
            "AquaLink modules that can operate on the detected schema."
        ),
    )

    missing_modules: list[str] = Field(
        default_factory=list,
        description=(
            "AquaLink modules whose schema requirements are not met."
        ),
    )

    recommendation: str = Field(
        ...,
        description=(
            "Human-readable compatibility recommendation."
        ),
    )