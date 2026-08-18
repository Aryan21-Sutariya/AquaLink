"""
Visualization schemas for the AquaLink ingestion pipeline.

The visualization layer is deterministic Python/Matplotlib.

It does not use AI.

Visualizations are generated only when:

    - the corresponding AquaLink module is compatible;
    - required canonical fields are present;
    - enough valid observations exist;
    - the visualization is scientifically meaningful.

Architecture:

    preprocessed DataFrame
            +
    compatible AquaLink modules
                ↓
        visualization_service
                ↓
          PNG artifact
                ↓
            image URL
                ↓
          frontend/API

IMPORTANT TRANSITION NOTE:

The current visualization service historically returned Base64-encoded
images directly in the JSON response.

`image_base64` is therefore retained as an OPTIONAL backward-compatible
field during the migration to URL-based PNG artifacts.

The final production contract should use:

    image_url

and the legacy:

    image_base64

field can be removed after visualization_service.py has been migrated.
"""

from pydantic import BaseModel, ConfigDict, Field, model_validator


# ============================================================================
# SINGLE VISUALIZATION
# ============================================================================


class VisualizationItem(BaseModel):
    """
    Metadata describing one generated AquaLink visualization.

    A visualization should normally be represented by `image_url`.

    `image_base64` remains temporarily supported for backward compatibility
    with the existing visualization service while the artifact-serving layer
    is migrated.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    # ------------------------------------------------------------------------
    # Visualization identity
    # ------------------------------------------------------------------------

    visualization_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
        description=(
            "Stable identifier for the generated visualization artifact."
        ),
    )

    module: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description=(
            "AquaLink module for which the visualization was generated."
        ),
    )

    plot_type: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description=(
            "Stable identifier for the visualization type."
        ),
    )

    # ------------------------------------------------------------------------
    # Human-readable metadata
    # ------------------------------------------------------------------------

    title: str = Field(
        ...,
        min_length=5,
        max_length=180,
        description=(
            "Human-readable visualization title."
        ),
    )

    description: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description=(
            "Explanation of what the visualization represents."
        ),
    )

    # ------------------------------------------------------------------------
    # Data provenance
    # ------------------------------------------------------------------------

    source_columns: list[str] = Field(
        default_factory=list,
        description=(
            "Canonical AquaLink fields used to generate the visualization."
        ),
    )

    observation_count: int = Field(
        ...,
        ge=0,
        description=(
            "Number of valid observations used to generate the plot."
        ),
    )

    # ------------------------------------------------------------------------
    # Rendered artifact metadata
    # ------------------------------------------------------------------------

    mime_type: str = Field(
        default="image/png",
        min_length=1,
        max_length=100,
        description=(
            "MIME type of the generated visualization artifact."
        ),
    )

    file_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description=(
            "Generated PNG filename when the visualization is persisted "
            "as a file."
        ),
    )

    # ------------------------------------------------------------------------
    # Production artifact URL
    # ------------------------------------------------------------------------

    image_url: str | None = Field(
        default=None,
        min_length=1,
        max_length=2000,
        description=(
            "Frontend-accessible URL for the generated PNG visualization."
        ),
    )

    # ------------------------------------------------------------------------
    # Legacy compatibility
    # ------------------------------------------------------------------------

    image_base64: str | None = Field(
        default=None,
        min_length=1,
        description=(
            "Legacy Base64-encoded visualization artifact. "
            "Retained temporarily for backward compatibility during the "
            "migration to URL-based PNG delivery."
        ),
    )

    # ------------------------------------------------------------------------
    # Contract validation
    # ------------------------------------------------------------------------

    @model_validator(mode="after")
    def validate_artifact_reference(self) -> "VisualizationItem":
        """
        Ensure every visualization has a usable artifact reference.

        During migration, either of the following is accepted:

            image_url
            image_base64

        Once the visualization service is fully migrated to PNG URLs,
        `image_url` should become mandatory and `image_base64` should
        be removed from the schema.
        """

        if not self.image_url and not self.image_base64:
            raise ValueError(
                "Visualization must contain either "
                "'image_url' or 'image_base64'."
            )

        return self


# ============================================================================
# VISUALIZATION RESULT
# ============================================================================


class VisualizationResult(BaseModel):
    """
    Complete result returned by visualization_service.

    Visualization generation is independent of ingestion success.

    Possible statuses:

        success
        skipped
        failed

    A visualization failure must never cause the dataset ingestion pipeline
    itself to fail.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    status: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description=(
            "Visualization execution status: success, skipped, or failed."
        ),
    )

    visualizations: list[VisualizationItem] = Field(
        default_factory=list,
        max_length=3,
        description=(
            "At most three high-value visualizations generated for "
            "compatible AquaLink modules."
        ),
    )

    message: str | None = Field(
        default=None,
        max_length=500,
        description=(
            "Additional visualization execution information."
        ),
    )