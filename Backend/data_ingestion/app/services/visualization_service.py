"""
AquaLink deterministic visualization service.

Generates high-value Matplotlib visualizations from the already-preprocessed
DataFrame.

Architecture:

    compatibility_result
            +
    preprocessed DataFrame
            ↓
    module-aware candidate generation
            ↓
    data sufficiency checks
            ↓
    smart non-redundant selection
            ↓
    Matplotlib rendering
            ↓
    PNG artifact persistence
            ↓
    VisualizationResult
            ↓
    frontend-accessible image URL

Rules:

    - Only compatible modules may generate plots.
    - No Gemini calls are made.
    - No raw-file access occurs here.
    - Unknown columns are never used automatically.
    - Plots require sufficient valid data.
    - Non-finite numeric values are excluded safely.
    - At most three plots are returned.
    - Compatible modules receive representation when suitable.
    - Visualization failures are contained inside this service.
    - Visualization generation must never break ingestion.
    - PNG artifacts are persisted separately from the JSON response.
    - The API response should expose image URLs rather than huge Base64 blobs.

This service owns visualization generation only.

It does NOT:
    - modify the dataset;
    - alter compatibility results;
    - calculate quality scores;
    - generate researcher recommendations;
    - call AI services.
"""

from __future__ import annotations

import io
import logging
import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

import matplotlib

# Server-safe Matplotlib backend.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from app.core import constants
from app.core.config import settings
from app.schemas.compatibility import CompatibilityResult
from app.schemas.visualization import (
    VisualizationItem,
    VisualizationResult,
)


logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION
# ============================================================================

# Maximum number of visualizations returned for one dataset.
_MAX_VISUALIZATIONS = 3

# Minimum number of usable observations required for a visualization.
_MIN_NUMERIC_OBSERVATIONS = 10
_MIN_SCATTER_OBSERVATIONS = 10
_MIN_TIME_SERIES_OBSERVATIONS = 10

# Minimum variation required for meaningful plots.
_MIN_UNIQUE_VALUES = 2

# Prevent unreadable species-frequency charts.
_MAX_SPECIES_CATEGORIES = 15

# Public URL prefix.
#
# This directory will be mounted by FastAPI in main.py in the next
# integration step.
_VISUALIZATION_URL_PREFIX = "/visualizations"


# ============================================================================
# INTERNAL PLOT CANDIDATE
# ============================================================================


@dataclass(frozen=True)
class _PlotCandidate:
    """
    Internal representation of a potential visualization.
    """

    module: str
    plot_type: str
    title: str
    description: str
    source_columns: tuple[str, ...]
    priority: int


# ============================================================================
# DATASET / ARTIFACT HELPERS
# ============================================================================


def _safe_dataset_slug(filename: str) -> str:
    """
    Convert an uploaded dataset filename into a filesystem-safe identifier.

    Example:

        "MODIS full dataset.csv"
            -> "MODIS_full_dataset"

    The slug is used only for the visualization artifact path.
    """

    stem = Path(filename).stem.strip()

    if not stem:
        stem = "dataset"

    slug = re.sub(
        r"[^A-Za-z0-9_-]+",
        "_",
        stem,
    )

    slug = re.sub(
        r"_+",
        "_",
        slug,
    )

    slug = slug.strip("_")

    return slug or "dataset"


def _get_visualization_output_directory(
    filename: str,
) -> tuple[Path, str]:
    """
    Return the directory where the current dataset's PNG artifacts are stored.

    Storage location:

        settings.TEMP_UPLOAD_DIR/
            visualizations/
                <dataset-slug>/
                    <plot>.png

    The existing TEMP_UPLOAD_DIR configuration is intentionally reused so
    this change does not require another runtime setting before the current
    pipeline is migrated fully.
    """

    dataset_slug = _safe_dataset_slug(
        filename
    )

    output_directory = (
        Path(settings.TEMP_UPLOAD_DIR)
        / "visualizations"
        / dataset_slug
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    return (
        output_directory,
        dataset_slug,
    )


def _build_artifact_name(
    candidate: _PlotCandidate,
) -> tuple[str, str]:
    """
    Build a unique visualization identifier and PNG filename.

    A UUID suffix prevents collisions when the same dataset is uploaded
    multiple times.
    """

    visualization_id = (
        f"{candidate.plot_type}_"
        f"{uuid.uuid4().hex[:12]}"
    )

    filename = (
        f"{visualization_id}.png"
    )

    return (
        visualization_id,
        filename,
    )


def _build_visualization_url(
    dataset_slug: str,
    file_name: str,
) -> str:
    """
    Build the frontend-accessible visualization URL.

    Example:

        /visualizations/modis_full_dataset/
        temperature_distribution_a1b2c3d4e5f6.png
    """

    encoded_dataset_slug = quote(
        dataset_slug,
        safe="",
    )

    encoded_file_name = quote(
        file_name,
        safe="",
    )

    return (
        f"{_VISUALIZATION_URL_PREFIX}/"
        f"{encoded_dataset_slug}/"
        f"{encoded_file_name}"
    )


def _persist_png_artifact(
    image_bytes: bytes,
    candidate: _PlotCandidate,
    dataset_slug: str,
    output_directory: Path,
) -> tuple[str, str]:
    """
    Persist one rendered visualization as a PNG file.

    Returns:
        (
            visualization_id,
            file_name,
        )

    Raises:
        OSError:
            When the PNG cannot be written safely.
    """

    visualization_id, file_name = (
        _build_artifact_name(
            candidate
        )
    )

    output_path = (
        output_directory
        / file_name
    )

    output_path.write_bytes(
        image_bytes
    )

    return (
        visualization_id,
        file_name,
    )


# ============================================================================
# DATA VALIDATION HELPERS
# ============================================================================


def _numeric_series(
    dataframe: pd.DataFrame,
    column_name: str,
) -> pd.Series | None:
    """
    Return a numeric Series containing only finite observations.

    Safely removes:

        - non-numeric values
        - NaN
        - positive infinity
        - negative infinity

    Unknown columns are never inferred automatically.
    """

    if column_name not in dataframe.columns:
        return None

    numeric = pd.to_numeric(
        dataframe[column_name],
        errors="coerce",
    )

    values = numeric.to_numpy(
        dtype=float,
        na_value=np.nan,
    )

    finite_mask = (
        numeric.notna().to_numpy()
        & np.isfinite(values)
    )

    numeric = numeric.loc[
        finite_mask
    ]

    if numeric.empty:
        return None

    return numeric


def _paired_numeric_data(
    dataframe: pd.DataFrame,
    x_column: str,
    y_column: str,
) -> pd.DataFrame | None:
    """
    Return rows where both numeric variables are valid and finite.

    At least `_MIN_SCATTER_OBSERVATIONS` paired observations are required.

    Both variables must also contain enough distinct values for the plot to
    have meaningful variation.
    """

    if (
        x_column not in dataframe.columns
        or y_column not in dataframe.columns
    ):
        return None

    pair = pd.DataFrame(
        {
            x_column: pd.to_numeric(
                dataframe[x_column],
                errors="coerce",
            ),
            y_column: pd.to_numeric(
                dataframe[y_column],
                errors="coerce",
            ),
        }
    )

    pair = pair.dropna()

    if pair.empty:
        return None

    x_values = pair[
        x_column
    ].to_numpy(
        dtype=float,
        na_value=np.nan,
    )

    y_values = pair[
        y_column
    ].to_numpy(
        dtype=float,
        na_value=np.nan,
    )

    finite_mask = (
        np.isfinite(x_values)
        & np.isfinite(y_values)
    )

    pair = pair.loc[
        finite_mask
    ]

    if (
        len(pair)
        < _MIN_SCATTER_OBSERVATIONS
    ):
        return None

    if (
        pair[x_column].nunique()
        < _MIN_UNIQUE_VALUES
        or
        pair[y_column].nunique()
        < _MIN_UNIQUE_VALUES
    ):
        return None

    return pair


def _valid_lat_lon(
    dataframe: pd.DataFrame,
) -> pd.DataFrame | None:
    """
    Return valid finite latitude/longitude observations.

    Valid ranges:

        latitude:
            -90 to +90

        longitude:
            -180 to +180
    """

    if (
        "latitude" not in dataframe.columns
        or "longitude" not in dataframe.columns
    ):
        return None

    spatial = pd.DataFrame(
        {
            "latitude": pd.to_numeric(
                dataframe["latitude"],
                errors="coerce",
            ),
            "longitude": pd.to_numeric(
                dataframe["longitude"],
                errors="coerce",
            ),
        }
    ).dropna()

    if spatial.empty:
        return None

    latitude_values = (
        spatial["latitude"].to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    longitude_values = (
        spatial["longitude"].to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    finite_mask = (
        np.isfinite(latitude_values)
        & np.isfinite(longitude_values)
    )

    spatial = spatial.loc[
        finite_mask
    ]

    spatial = spatial[
        spatial["latitude"].between(
            -90.0,
            90.0,
        )
        &
        spatial["longitude"].between(
            -180.0,
            180.0,
        )
    ]

    if (
        len(spatial)
        < _MIN_SCATTER_OBSERVATIONS
    ):
        return None

    if (
        spatial["latitude"].nunique()
        < _MIN_UNIQUE_VALUES
        or
        spatial["longitude"].nunique()
        < _MIN_UNIQUE_VALUES
    ):
        return None

    return spatial


def _valid_species_series(
    dataframe: pd.DataFrame,
) -> pd.Series | None:
    """
    Return meaningful non-empty species labels.

    Taxonomic interpretation is intentionally outside this service.
    """

    if (
        "species_name"
        not in dataframe.columns
    ):
        return None

    species = (
        dataframe["species_name"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    species = species[
        species != ""
    ]

    if (
        len(species)
        < _MIN_NUMERIC_OBSERVATIONS
    ):
        return None

    if (
        species.nunique()
        < _MIN_UNIQUE_VALUES
    ):
        return None

    return species


# ============================================================================
# MODULE CANDIDATES — OCEANOGRAPHIC
# ============================================================================


def _oceanographic_candidates(
    dataframe: pd.DataFrame,
) -> list[_PlotCandidate]:
    """
    Generate meaningful oceanographic visualization candidates.
    """

    candidates: list[_PlotCandidate] = []

    temperature = _numeric_series(
        dataframe,
        "water_temperature_celsius",
    )

    salinity = _numeric_series(
        dataframe,
        "salinity_ppt",
    )

    depth = _numeric_series(
        dataframe,
        "depth_meters",
    )

    # ------------------------------------------------------------------------
    # Temperature distribution
    # ------------------------------------------------------------------------

    if temperature is not None:
        candidates.append(
            _PlotCandidate(
                module=constants.MODULE_OCEANOGRAPHIC,
                plot_type="temperature_distribution",
                title="Water Temperature Distribution",
                description=(
                    "Distribution of valid water-temperature observations."
                ),
                source_columns=(
                    "water_temperature_celsius",
                ),
                priority=100,
            )
        )

    # ------------------------------------------------------------------------
    # Salinity distribution
    # ------------------------------------------------------------------------

    if salinity is not None:
        candidates.append(
            _PlotCandidate(
                module=constants.MODULE_OCEANOGRAPHIC,
                plot_type="salinity_distribution",
                title="Salinity Distribution",
                description=(
                    "Distribution of valid salinity observations."
                ),
                source_columns=(
                    "salinity_ppt",
                ),
                priority=90,
            )
        )

    # ------------------------------------------------------------------------
    # Temperature vs salinity
    # ------------------------------------------------------------------------

    if (
        temperature is not None
        and salinity is not None
        and _paired_numeric_data(
            dataframe,
            "salinity_ppt",
            "water_temperature_celsius",
        ) is not None
    ):
        candidates.append(
            _PlotCandidate(
                module=constants.MODULE_OCEANOGRAPHIC,
                plot_type="temperature_salinity_relationship",
                title="Water Temperature vs Salinity",
                description=(
                    "Exploratory relationship between water temperature "
                    "and salinity for observations where both are valid."
                ),
                source_columns=(
                    "water_temperature_celsius",
                    "salinity_ppt",
                ),
                priority=98,
            )
        )

    # ------------------------------------------------------------------------
    # Temperature vs depth
    # ------------------------------------------------------------------------

    if (
        depth is not None
        and temperature is not None
        and _paired_numeric_data(
            dataframe,
            "depth_meters",
            "water_temperature_celsius",
        ) is not None
    ):
        candidates.append(
            _PlotCandidate(
                module=constants.MODULE_OCEANOGRAPHIC,
                plot_type="temperature_depth",
                title="Water Temperature vs Depth",
                description=(
                    "Exploratory variation of water temperature across depth."
                ),
                source_columns=(
                    "depth_meters",
                    "water_temperature_celsius",
                ),
                priority=94,
            )
        )

    # ------------------------------------------------------------------------
    # Salinity vs depth
    # ------------------------------------------------------------------------

    if (
        depth is not None
        and salinity is not None
        and _paired_numeric_data(
            dataframe,
            "depth_meters",
            "salinity_ppt",
        ) is not None
    ):
        candidates.append(
            _PlotCandidate(
                module=constants.MODULE_OCEANOGRAPHIC,
                plot_type="salinity_depth",
                title="Salinity vs Depth",
                description=(
                    "Exploratory variation of salinity across depth."
                ),
                source_columns=(
                    "depth_meters",
                    "salinity_ppt",
                ),
                priority=85,
            )
        )

    return candidates


# ============================================================================
# MODULE CANDIDATES — SPATIAL
# ============================================================================


def _spatial_candidates(
    dataframe: pd.DataFrame,
) -> list[_PlotCandidate]:
    """
    Generate spatial visualization candidates.
    """

    candidates: list[_PlotCandidate] = []

    spatial = _valid_lat_lon(
        dataframe
    )

    if spatial is None:
        return candidates

    # ------------------------------------------------------------------------
    # Sampling locations
    # ------------------------------------------------------------------------

    candidates.append(
        _PlotCandidate(
            module=constants.MODULE_SPATIAL_MAPPING,
            plot_type="sampling_locations",
            title="Sampling Locations",
            description=(
                "Geographic distribution of valid sampling observations."
            ),
            source_columns=(
                "latitude",
                "longitude",
            ),
            priority=100,
        )
    )

    # ------------------------------------------------------------------------
    # Spatial environmental distributions
    # ------------------------------------------------------------------------

    spatial_environmental_fields = (
        (
            "water_temperature_celsius",
            "temperature_spatial_distribution",
            "Spatial Distribution of Water Temperature",
            97,
        ),
        (
            "salinity_ppt",
            "salinity_spatial_distribution",
            "Spatial Distribution of Salinity",
            96,
        ),
        (
            "depth_meters",
            "depth_spatial_distribution",
            "Spatial Distribution of Depth",
            88,
        ),
    )

    for (
        field,
        plot_type,
        title,
        priority,
    ) in spatial_environmental_fields:

        if _numeric_series(
            dataframe,
            field,
        ) is None:
            continue

        candidates.append(
            _PlotCandidate(
                module=constants.MODULE_SPATIAL_MAPPING,
                plot_type=plot_type,
                title=title,
                description=(
                    f"Spatial distribution of {field} across valid "
                    "geographic observations."
                ),
                source_columns=(
                    "latitude",
                    "longitude",
                    field,
                ),
                priority=priority,
            )
        )

    return candidates


# ============================================================================
# MODULE CANDIDATES — SPECIES
# ============================================================================


def _species_candidates(
    dataframe: pd.DataFrame,
) -> list[_PlotCandidate]:
    """
    Generate species/biodiversity visualization candidates.
    """

    candidates: list[_PlotCandidate] = []

    species = _valid_species_series(
        dataframe
    )

    if species is None:
        return candidates

    # ------------------------------------------------------------------------
    # Top species frequency
    # ------------------------------------------------------------------------

    candidates.append(
        _PlotCandidate(
            module=constants.MODULE_SPECIES_IDENTIFICATION,
            plot_type="top_species_frequency",
            title="Most Frequently Observed Species",
            description=(
                "Most frequently recorded species in the dataset."
            ),
            source_columns=(
                "species_name",
            ),
            priority=100,
        )
    )

    # ------------------------------------------------------------------------
    # Species richness over time
    # ------------------------------------------------------------------------

    if (
        "observation_date"
        in dataframe.columns
        and
        pd.api.types.is_datetime64_any_dtype(
            dataframe["observation_date"]
        )
    ):
        temporal = dataframe[
            [
                "observation_date",
                "species_name",
            ]
        ].dropna()

        if (
            len(temporal)
            >= _MIN_TIME_SERIES_OBSERVATIONS
            and
            temporal["observation_date"].nunique()
            >= _MIN_UNIQUE_VALUES
        ):
            candidates.append(
                _PlotCandidate(
                    module=constants.MODULE_SPECIES_IDENTIFICATION,
                    plot_type="species_richness_over_time",
                    title="Species Richness Over Time",
                    description=(
                        "Number of unique observed species across "
                        "observation dates."
                    ),
                    source_columns=(
                        "observation_date",
                        "species_name",
                    ),
                    priority=97,
                )
            )

    # ------------------------------------------------------------------------
    # Species spatial distribution
    # ------------------------------------------------------------------------

    if _valid_lat_lon(dataframe) is not None:

        required_columns = {
            "latitude",
            "longitude",
            "species_name",
        }

        if required_columns.issubset(
            dataframe.columns
        ):
            spatial_species = dataframe[
                [
                    "latitude",
                    "longitude",
                    "species_name",
                ]
            ].copy()

            spatial_species[
                "latitude"
            ] = pd.to_numeric(
                spatial_species["latitude"],
                errors="coerce",
            )

            spatial_species[
                "longitude"
            ] = pd.to_numeric(
                spatial_species["longitude"],
                errors="coerce",
            )

            spatial_species[
                "species_name"
            ] = (
                spatial_species["species_name"]
                .astype(str)
                .str.strip()
            )

            spatial_species = spatial_species[
                spatial_species["species_name"] != ""
            ]

            spatial_species = spatial_species.dropna(
                subset=[
                    "latitude",
                    "longitude",
                ]
            )

            if (
                len(spatial_species)
                >= _MIN_SCATTER_OBSERVATIONS
            ):
                candidates.append(
                    _PlotCandidate(
                        module=constants.MODULE_SPECIES_IDENTIFICATION,
                        plot_type="species_spatial_distribution",
                        title="Species Observation Distribution",
                        description=(
                            "Geographic distribution of species observations."
                        ),
                        source_columns=(
                            "latitude",
                            "longitude",
                            "species_name",
                        ),
                        priority=92,
                    )
                )

    return candidates


# ============================================================================
# PLOT GENERATORS
# ============================================================================


def _figure_to_png(
    figure,
) -> bytes:
    """
    Render a Matplotlib figure to PNG bytes and close it safely.
    """

    buffer = io.BytesIO()

    try:
        figure.savefig(
            buffer,
            format="png",
            dpi=160,
            bbox_inches="tight",
        )

        buffer.seek(0)

        return buffer.read()

    finally:
        plt.close(
            figure
        )


def _plot_temperature_distribution(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    series = _numeric_series(
        dataframe,
        "water_temperature_celsius",
    )

    if (
        series is None
        or
        len(series)
        < _MIN_NUMERIC_OBSERVATIONS
    ):
        raise ValueError(
            "Not enough valid temperature observations."
        )

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    ax.hist(
        series,
        bins=20,
        edgecolor="black",
    )

    ax.set_title(
        "Water Temperature Distribution"
    )
    ax.set_xlabel(
        "Water Temperature (°C)"
    )
    ax.set_ylabel(
        "Frequency"
    )

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(series),
    )


def _plot_salinity_distribution(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    series = _numeric_series(
        dataframe,
        "salinity_ppt",
    )

    if (
        series is None
        or
        len(series)
        < _MIN_NUMERIC_OBSERVATIONS
    ):
        raise ValueError(
            "Not enough valid salinity observations."
        )

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    ax.hist(
        series,
        bins=20,
        edgecolor="black",
    )

    ax.set_title(
        "Salinity Distribution"
    )
    ax.set_xlabel(
        "Salinity"
    )
    ax.set_ylabel(
        "Frequency"
    )

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(series),
    )


def _plot_temperature_salinity(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    pair = _paired_numeric_data(
        dataframe,
        "salinity_ppt",
        "water_temperature_celsius",
    )

    if pair is None:
        raise ValueError(
            "Insufficient paired temperature/salinity observations."
        )

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    ax.scatter(
        pair["salinity_ppt"],
        pair["water_temperature_celsius"],
        alpha=0.65,
    )

    ax.set_title(
        "Water Temperature vs Salinity"
    )
    ax.set_xlabel(
        "Salinity"
    )
    ax.set_ylabel(
        "Water Temperature (°C)"
    )

    ax.grid(
        alpha=0.25
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(pair),
    )


def _plot_temperature_depth(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    pair = _paired_numeric_data(
        dataframe,
        "depth_meters",
        "water_temperature_celsius",
    )

    if pair is None:
        raise ValueError(
            "Insufficient paired depth/temperature observations."
        )

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    ax.scatter(
        pair["depth_meters"],
        pair["water_temperature_celsius"],
        alpha=0.65,
    )

    ax.set_title(
        "Water Temperature vs Depth"
    )
    ax.set_xlabel(
        "Depth (m)"
    )
    ax.set_ylabel(
        "Water Temperature (°C)"
    )

    ax.grid(
        alpha=0.25
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(pair),
    )


def _plot_salinity_depth(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    pair = _paired_numeric_data(
        dataframe,
        "depth_meters",
        "salinity_ppt",
    )

    if pair is None:
        raise ValueError(
            "Insufficient paired depth/salinity observations."
        )

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    ax.scatter(
        pair["depth_meters"],
        pair["salinity_ppt"],
        alpha=0.65,
    )

    ax.set_title(
        "Salinity vs Depth"
    )
    ax.set_xlabel(
        "Depth (m)"
    )
    ax.set_ylabel(
        "Salinity"
    )

    ax.grid(
        alpha=0.25
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(pair),
    )


def _plot_sampling_locations(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    spatial = _valid_lat_lon(
        dataframe
    )

    if spatial is None:
        raise ValueError(
            "Insufficient valid spatial observations."
        )

    fig, ax = plt.subplots(
        figsize=(9, 6)
    )

    ax.scatter(
        spatial["longitude"],
        spatial["latitude"],
        alpha=0.65,
        s=28,
    )

    ax.set_title(
        "Sampling Locations"
    )
    ax.set_xlabel(
        "Longitude"
    )
    ax.set_ylabel(
        "Latitude"
    )

    ax.grid(
        alpha=0.25
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(spatial),
    )


def _plot_spatial_numeric(
    dataframe: pd.DataFrame,
    field: str,
    title: str,
    colorbar_label: str,
) -> tuple[bytes, int]:

    if field not in dataframe.columns:
        raise ValueError(
            f"Field '{field}' is unavailable."
        )

    if _valid_lat_lon(dataframe) is None:
        raise ValueError(
            "Insufficient valid spatial observations."
        )

    combined = pd.DataFrame(
        {
            "longitude": pd.to_numeric(
                dataframe["longitude"],
                errors="coerce",
            ),
            "latitude": pd.to_numeric(
                dataframe["latitude"],
                errors="coerce",
            ),
            "value": pd.to_numeric(
                dataframe[field],
                errors="coerce",
            ),
        }
    ).dropna()

    if combined.empty:
        raise ValueError(
            "No valid spatial/environmental observations."
        )

    longitude_values = (
        combined["longitude"].to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    latitude_values = (
        combined["latitude"].to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    value_values = (
        combined["value"].to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    finite_mask = (
        np.isfinite(longitude_values)
        & np.isfinite(latitude_values)
        & np.isfinite(value_values)
    )

    combined = combined.loc[
        finite_mask
    ]

    combined = combined[
        combined["latitude"].between(
            -90.0,
            90.0,
        )
        &
        combined["longitude"].between(
            -180.0,
            180.0,
        )
    ]

    if (
        len(combined)
        < _MIN_SCATTER_OBSERVATIONS
    ):
        raise ValueError(
            "Insufficient paired spatial/environmental observations."
        )

    if (
        combined["value"].nunique()
        < _MIN_UNIQUE_VALUES
    ):
        raise ValueError(
            f"Field '{field}' does not contain enough variation "
            "for a meaningful spatial distribution."
        )

    fig, ax = plt.subplots(
        figsize=(9, 6)
    )

    points = ax.scatter(
        combined["longitude"],
        combined["latitude"],
        c=combined["value"],
        alpha=0.7,
        s=30,
    )

    ax.set_title(
        title
    )
    ax.set_xlabel(
        "Longitude"
    )
    ax.set_ylabel(
        "Latitude"
    )

    ax.grid(
        alpha=0.2
    )

    fig.colorbar(
        points,
        ax=ax,
        label=colorbar_label,
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(combined),
    )


def _plot_top_species_frequency(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    species = _valid_species_series(
        dataframe
    )

    if species is None:
        raise ValueError(
            "Insufficient species observations."
        )

    counts = (
        species
        .value_counts()
        .head(
            _MAX_SPECIES_CATEGORIES
        )
        .sort_values()
    )

    if counts.empty:
        raise ValueError(
            "No species frequency data is available."
        )

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    ax.barh(
        counts.index.astype(str),
        counts.values,
    )

    ax.set_title(
        "Most Frequently Observed Species"
    )
    ax.set_xlabel(
        "Observations"
    )
    ax.set_ylabel(
        "Species"
    )

    ax.grid(
        axis="x",
        alpha=0.25,
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(species),
    )


def _plot_species_richness_over_time(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    required_columns = {
        "observation_date",
        "species_name",
    }

    if not required_columns.issubset(
        dataframe.columns
    ):
        raise ValueError(
            "Temporal species fields are unavailable."
        )

    temporal = dataframe[
        [
            "observation_date",
            "species_name",
        ]
    ].dropna()

    if (
        len(temporal)
        < _MIN_TIME_SERIES_OBSERVATIONS
    ):
        raise ValueError(
            "Insufficient temporal species observations."
        )

    if not pd.api.types.is_datetime64_any_dtype(
        temporal["observation_date"]
    ):
        raise ValueError(
            "Observation date is not in datetime format."
        )

    temporal["species_name"] = (
        temporal["species_name"]
        .astype(str)
        .str.strip()
    )

    temporal = temporal[
        temporal["species_name"] != ""
    ]

    if temporal.empty:
        raise ValueError(
            "No valid species observations remain."
        )

    richness = (
        temporal
        .assign(
            observation_day=temporal[
                "observation_date"
            ].dt.floor("D")
        )
        .groupby(
            "observation_day"
        )[
            "species_name"
        ]
        .nunique()
    )

    if (
        len(richness)
        < _MIN_UNIQUE_VALUES
    ):
        raise ValueError(
            "Not enough distinct dates for a richness trend."
        )

    fig, ax = plt.subplots(
        figsize=(10, 5.5)
    )

    ax.plot(
        richness.index,
        richness.values,
        marker="o",
        linewidth=1.5,
    )

    ax.set_title(
        "Species Richness Over Time"
    )
    ax.set_xlabel(
        "Observation Date"
    )
    ax.set_ylabel(
        "Unique Species"
    )

    ax.grid(
        alpha=0.25
    )

    fig.autofmt_xdate()
    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(temporal),
    )


def _plot_species_spatial_distribution(
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:

    required = {
        "latitude",
        "longitude",
        "species_name",
    }

    if not required.issubset(
        dataframe.columns
    ):
        raise ValueError(
            "Species spatial fields are unavailable."
        )

    spatial = dataframe[
        [
            "latitude",
            "longitude",
            "species_name",
        ]
    ].copy()

    spatial["latitude"] = pd.to_numeric(
        spatial["latitude"],
        errors="coerce",
    )

    spatial["longitude"] = pd.to_numeric(
        spatial["longitude"],
        errors="coerce",
    )

    spatial["species_name"] = (
        spatial["species_name"]
        .astype(str)
        .str.strip()
    )

    spatial = spatial[
        spatial["species_name"] != ""
    ]

    spatial = spatial.dropna(
        subset=[
            "latitude",
            "longitude",
        ]
    )

    if spatial.empty:
        raise ValueError(
            "No valid spatial species observations."
        )

    latitude_values = (
        spatial["latitude"].to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    longitude_values = (
        spatial["longitude"].to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    finite_mask = (
        np.isfinite(latitude_values)
        & np.isfinite(longitude_values)
    )

    spatial = spatial.loc[
        finite_mask
    ]

    spatial = spatial[
        spatial["latitude"].between(
            -90.0,
            90.0,
        )
        &
        spatial["longitude"].between(
            -180.0,
            180.0,
        )
    ]

    if (
        len(spatial)
        < _MIN_SCATTER_OBSERVATIONS
    ):
        raise ValueError(
            "Insufficient valid spatial species observations."
        )

    fig, ax = plt.subplots(
        figsize=(9, 6)
    )

    # Intentionally no species legend here because a large species
    # vocabulary would make the geographic plot unreadable.
    ax.scatter(
        spatial["longitude"],
        spatial["latitude"],
        alpha=0.6,
        s=28,
    )

    ax.set_title(
        "Species Observation Distribution"
    )
    ax.set_xlabel(
        "Longitude"
    )
    ax.set_ylabel(
        "Latitude"
    )

    ax.grid(
        alpha=0.25
    )

    fig.tight_layout()

    return (
        _figure_to_png(fig),
        len(spatial),
    )


# ============================================================================
# RENDERING DISPATCH
# ============================================================================


def _render_candidate(
    candidate: _PlotCandidate,
    dataframe: pd.DataFrame,
) -> tuple[bytes, int]:
    """
    Render one selected candidate using its dedicated generator.
    """

    generators = {
        "temperature_distribution": (
            _plot_temperature_distribution
        ),
        "salinity_distribution": (
            _plot_salinity_distribution
        ),
        "temperature_salinity_relationship": (
            _plot_temperature_salinity
        ),
        "temperature_depth": (
            _plot_temperature_depth
        ),
        "salinity_depth": (
            _plot_salinity_depth
        ),
        "sampling_locations": (
            _plot_sampling_locations
        ),
        "temperature_spatial_distribution": (
            lambda dataframe_: _plot_spatial_numeric(
                dataframe_,
                "water_temperature_celsius",
                "Spatial Distribution of Water Temperature",
                "Temperature (°C)",
            )
        ),
        "salinity_spatial_distribution": (
            lambda dataframe_: _plot_spatial_numeric(
                dataframe_,
                "salinity_ppt",
                "Spatial Distribution of Salinity",
                "Salinity",
            )
        ),
        "depth_spatial_distribution": (
            lambda dataframe_: _plot_spatial_numeric(
                dataframe_,
                "depth_meters",
                "Spatial Distribution of Depth",
                "Depth (m)",
            )
        ),
        "top_species_frequency": (
            _plot_top_species_frequency
        ),
        "species_richness_over_time": (
            _plot_species_richness_over_time
        ),
        "species_spatial_distribution": (
            _plot_species_spatial_distribution
        ),
    }

    generator = generators.get(
        candidate.plot_type
    )

    if generator is None:
        raise ValueError(
            f"Unsupported visualization type: "
            f"{candidate.plot_type}"
        )

    return generator(
        dataframe
    )


# ============================================================================
# CANDIDATE COLLECTION
# ============================================================================


def _collect_candidates(
    dataframe: pd.DataFrame,
    compatibility_result: CompatibilityResult,
) -> list[_PlotCandidate]:
    """
    Collect visualization candidates only for compatible modules.

    No unknown column is considered automatically.
    """

    available_modules = set(
        compatibility_result.available_modules
    )

    candidates: list[
        _PlotCandidate
    ] = []

    if (
        constants.MODULE_OCEANOGRAPHIC
        in available_modules
    ):
        candidates.extend(
            _oceanographic_candidates(
                dataframe
            )
        )

    if (
        constants.MODULE_SPECIES_IDENTIFICATION
        in available_modules
    ):
        candidates.extend(
            _species_candidates(
                dataframe
            )
        )

    if (
        constants.MODULE_SPATIAL_MAPPING
        in available_modules
    ):
        candidates.extend(
            _spatial_candidates(
                dataframe
            )
        )

    return candidates


# ============================================================================
# SMART SELECTION
# ============================================================================


def _select_candidates(
    candidates: list[_PlotCandidate],
    available_modules: list[str],
) -> list[_PlotCandidate]:
    """
    Select at most three high-value, non-redundant visualizations.

    Strategy:

        1. Prefer one strong visualization per compatible module.
        2. Fill remaining slots with strongest candidates.
        3. Never repeat a plot type.
        4. Never exceed three plots.

    The order of `available_modules` is preserved for deterministic
    selection behavior.
    """

    if not candidates:
        return []

    candidates = sorted(
        candidates,
        key=lambda candidate: (
            -candidate.priority,
            candidate.plot_type,
        ),
    )

    selected: list[
        _PlotCandidate
    ] = []

    selected_plot_types: set[str] = set()

    # ------------------------------------------------------------------------
    # Pass 1 — represent each compatible module
    # ------------------------------------------------------------------------

    for module in available_modules:

        module_candidates = [
            candidate
            for candidate in candidates
            if candidate.module == module
        ]

        for candidate in module_candidates:

            if (
                candidate.plot_type
                in selected_plot_types
            ):
                continue

            selected.append(
                candidate
            )

            selected_plot_types.add(
                candidate.plot_type
            )

            break

        if (
            len(selected)
            >= _MAX_VISUALIZATIONS
        ):
            return selected

    # ------------------------------------------------------------------------
    # Pass 2 — fill remaining slots with strongest useful plots
    # ------------------------------------------------------------------------

    for candidate in candidates:

        if (
            len(selected)
            >= _MAX_VISUALIZATIONS
        ):
            break

        if (
            candidate.plot_type
            in selected_plot_types
        ):
            continue

        selected.append(
            candidate
        )

        selected_plot_types.add(
            candidate.plot_type
        )

    return selected


# ============================================================================
# PUBLIC SERVICE
# ============================================================================


def generate_visualizations(
    dataframe: pd.DataFrame,
    compatibility_result: CompatibilityResult,
) -> VisualizationResult:
    """
    Generate up to three useful visualizations for compatible modules.

    The function is fully deterministic.

    It:

        1. validates basic input state;
        2. selects only compatible modules;
        3. generates high-value candidates;
        4. selects at most three non-redundant plots;
        5. renders each selected plot;
        6. persists each PNG;
        7. returns frontend-accessible URLs.

    Visualization generation is intentionally isolated from the main
    ingestion path. Any visualization failure results in a safe response
    rather than pipeline failure.
    """

    # =========================================================================
    # 1. EMPTY DATASET
    # =========================================================================

    if dataframe.empty:

        return VisualizationResult(
            status="skipped",
            visualizations=[],
            message=(
                "Visualization was skipped because the processed "
                "dataset contains no rows."
            ),
        )

    # =========================================================================
    # 2. NO COMPATIBLE MODULES
    # =========================================================================

    if not compatibility_result.available_modules:

        return VisualizationResult(
            status="skipped",
            visualizations=[],
            message=(
                "Visualization was skipped because no AquaLink "
                "module is currently compatible."
            ),
        )

    # =========================================================================
    # 3. PREPARE ARTIFACT DIRECTORY
    # =========================================================================

    try:
        output_directory, dataset_slug = (
            _get_visualization_output_directory(
                compatibility_result.filename
            )
        )

    except Exception as exc:

        logger.exception(
            (
                "Visualization artifact directory could not be prepared "
                "for '%s'."
            ),
            compatibility_result.filename,
        )

        return VisualizationResult(
            status="failed",
            visualizations=[],
            message=(
                "Visualization generation was skipped because the "
                "artifact storage directory could not be prepared."
            ),
        )

    # =========================================================================
    # 4. COLLECT CANDIDATES
    # =========================================================================

    try:
        candidates = _collect_candidates(
            dataframe=dataframe,
            compatibility_result=compatibility_result,
        )

    except Exception as exc:

        logger.exception(
            (
                "Visualization candidate generation failed for '%s'."
            ),
            compatibility_result.filename,
        )

        return VisualizationResult(
            status="failed",
            visualizations=[],
            message=(
                "Visualization candidate generation failed safely; "
                "dataset ingestion can continue."
            ),
        )

    # =========================================================================
    # 5. SMART SELECTION
    # =========================================================================

    selected = _select_candidates(
        candidates=candidates,
        available_modules=(
            compatibility_result.available_modules
        ),
    )

    if not selected:

        return VisualizationResult(
            status="skipped",
            visualizations=[],
            message=(
                "No visualization had enough valid observations "
                "or required fields to be generated safely."
            ),
        )

    # =========================================================================
    # 6. RENDER + PERSIST
    # =========================================================================

    generated: list[
        VisualizationItem
    ] = []

    for candidate in selected:

        try:

            # ---------------------------------------------------------------
            # Render PNG in memory.
            # ---------------------------------------------------------------

            (
                image_bytes,
                observation_count,
            ) = _render_candidate(
                candidate=candidate,
                dataframe=dataframe,
            )

            if not image_bytes:
                raise ValueError(
                    "Rendered visualization was empty."
                )

            # ---------------------------------------------------------------
            # Persist PNG artifact.
            # ---------------------------------------------------------------

            (
                visualization_id,
                file_name,
            ) = _persist_png_artifact(
                image_bytes=image_bytes,
                candidate=candidate,
                dataset_slug=dataset_slug,
                output_directory=output_directory,
            )

            # ---------------------------------------------------------------
            # Build frontend URL.
            # ---------------------------------------------------------------

            image_url = _build_visualization_url(
                dataset_slug=dataset_slug,
                file_name=file_name,
            )

            # ---------------------------------------------------------------
            # Build API contract.
            # ---------------------------------------------------------------

            generated.append(
                VisualizationItem(
                    visualization_id=(
                        visualization_id
                    ),
                    module=(
                        candidate.module
                    ),
                    plot_type=(
                        candidate.plot_type
                    ),
                    title=(
                        candidate.title
                    ),
                    description=(
                        candidate.description
                    ),
                    source_columns=list(
                        candidate.source_columns
                    ),
                    observation_count=(
                        observation_count
                    ),
                    mime_type="image/png",
                    file_name=file_name,
                    image_url=image_url,
                )
            )

        except Exception as exc:

            # One broken plot must never break the remaining plots.
            logger.warning(
                (
                    "Visualization '%s' could not be "
                    "generated or persisted: %s"
                ),
                candidate.plot_type,
                exc,
                exc_info=True,
            )

    # =========================================================================
    # 7. NO SUCCESSFUL PLOTS
    # =========================================================================

    if not generated:

        return VisualizationResult(
            status="failed",
            visualizations=[],
            message=(
                "Visualization generation was attempted, but no "
                "selected plot could be rendered successfully."
            ),
        )

    # =========================================================================
    # 8. SUCCESS
    # =========================================================================

    return VisualizationResult(
        status="success",
        visualizations=generated,
        message=(
            f"Generated {len(generated)} useful visualization(s) "
            "for the compatible AquaLink module(s)."
        ),
    )