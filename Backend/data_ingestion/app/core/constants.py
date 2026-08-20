"""
Centralized application constants for the AquaLink data ingestion pipeline.

This module contains deploy-time constants only:

    - supported file extensions
    - dataset-size thresholds
    - quality-score thresholds
    - canonical dataset fields
    - column aliases
    - AquaLink module profiles
    - module compatibility requirements
    - preprocessing metadata
    - shared matching vocabulary

This module must NOT:

    - read environment variables
    - read files
    - perform compatibility decisions
    - perform preprocessing
    - call AI services
    - contain runtime business logic

Runtime configuration belongs in:

    app.core.config


AquaLink currently supports three downstream modules:

    1. Oceanographic
    2. Species Identification
    3. Spatial Mapping

IMPORTANT ARCHITECTURE RULE:

A dataset does NOT need every canonical field to be useful.

Module compatibility is evaluated independently.

Examples:

    latitude + longitude
        -> Spatial Mapping

    species_name
        -> Species Identification

    temperature OR salinity OR depth
        -> Oceanographic
"""

from enum import Enum
from typing import Final


# ============================================================================
# SUPPORTED DATASET FILE EXTENSIONS
# ============================================================================

SUPPORTED_DATASET_EXTENSIONS: Final[
    tuple[str, ...]
] = (
    ".csv",
    ".xlsx",
    ".xls",
)


# ============================================================================
# DATASET SIZE CATEGORIES
# ============================================================================


class DatasetSizeCategory(str, Enum):
    """Labels used to classify uploaded datasets by final row count."""

    SMALL = "SMALL"
    MEDIUM = "MEDIUM"
    LARGE = "LARGE"


# ============================================================================
# DATASET SIZE THRESHOLDS
# ============================================================================

# Used only by summary_service.py.
#
# These thresholds do NOT:
#
#     - reject uploads
#     - affect compatibility
#     - affect preprocessing
#     - limit file size

DATASET_SIZE_THRESHOLD_SMALL: Final[int] = 1_000
DATASET_SIZE_THRESHOLD_MEDIUM: Final[int] = 100_000


# ============================================================================
# QUALITY SCORE LEVELS
# ============================================================================


class QualityScoreLevel(str, Enum):
    """Labels representing dataset-quality tiers."""

    EXCELLENT = "EXCELLENT"
    GOOD = "GOOD"
    ACCEPTABLE = "ACCEPTABLE"
    POOR = "POOR"


QUALITY_SCORE_THRESHOLD_EXCELLENT: Final[float] = 90.0
QUALITY_SCORE_THRESHOLD_GOOD: Final[float] = 75.0
QUALITY_SCORE_THRESHOLD_ACCEPTABLE: Final[float] = 60.0


# ============================================================================
# DATASET COLUMN ALIASES
# ============================================================================

# Each canonical field maps to realistic incoming dataset header variants.
#
# compatibility_service.py is responsible for:
#
#     - normalization
#     - tokenization
#     - alias matching
#     - typo correction
#     - fuzzy scoring
#     - ambiguity detection
#     - semantic false-positive protection
#
# This file only stores the vocabulary/policy.

COLUMN_ALIASES: Final[
    dict[str, list[str]]
] = {

    # ========================================================================
    # SPATIAL FIELDS
    # ========================================================================

    "latitude": [
        "lat",
        "Lat",
        "LAT",
        "latitude",
        "Latitude",
        "LATITUDE",
        "latitude_deg",
        "Latitude_deg",
        "lat_deg",
        "lat_dd",
        "lat_decimal",
        "decimal_latitude",
        "decimallatitude",
        "DecimalLatitude",
        "Decimal_Latitude",
        "y_coord",
        "y_coordinate",
        "coord_y",
        "gps_lat",
        "gps_latitude",
        "GPS_Latitude",
        "station_latitude",
        "site_latitude",
        "sample_latitude",
        "survey_latitude",
        "observation_latitude",
        "event_latitude",
        "geo_lat",
        "geolat",
        "lat_wgs84",
        "latitude_wgs84",
        "LatitudeWGS84",
        "lat_value",
        "latitude_value",
        "Latitude (DD)",
        "LatDeg",
        "buoy_latitude",
        "vessel_latitude",
    ],

    "longitude": [
        "lon",
        "Lon",
        "LON",
        "lng",
        "Lng",
        "LNG",
        "long",
        "Long",
        "LONG",
        "longitude",
        "Longitude",
        "LONGITUDE",
        "longitude_deg",
        "Longitude_deg",
        "lon_deg",
        "lon_dd",
        "lon_decimal",
        "decimal_longitude",
        "decimallongitude",
        "DecimalLongitude",
        "Decimal_Longitude",
        "x_coord",
        "x_coordinate",
        "coord_x",
        "gps_lon",
        "gps_longitude",
        "GPS_Longitude",
        "station_longitude",
        "site_longitude",
        "sample_longitude",
        "survey_longitude",
        "observation_longitude",
        "event_longitude",
        "geo_lon",
        "geolong",
        "lon_wgs84",
        "longitude_wgs84",
        "LongitudeWGS84",
        "lon_value",
        "longitude_value",
        "Longitude (DD)",
        "LonDeg",
        "buoy_longitude",
        "vessel_longitude",
    ],

    # ========================================================================
    # SPECIES / BIODIVERSITY
    # ========================================================================

    "species_name": [
        "species",
        "Species",
        "SPECIES",
        "species_name",
        "Species Name",
        "Species_Name",
        "SpeciesName",
        "SPECIES_NAME",
        "scientific_name",
        "Scientific Name",
        "Scientific_Name",
        "ScientificName",
        "scientificname",
        "taxon",
        "Taxon",
        "taxon_name",
        "Taxon Name",
        "Taxon_Name",
        "TaxonName",
        "taxonomic_name",
        "Taxonomic Name",
        "accepted_name",
        "Accepted Name",
        "AcceptedName",
        "organism",
        "Organism",
        "organism_name",
        "Organism Name",
        "observed_species",
        "Observed Species",
        "species_observed",
        "Species Observed",
        "species_identified",
        "Species Identified",
        "identified_species",
        "Identified Species",
        "detected_species",
        "Detected Species",
        "marine_species",
        "Marine Species",
        "coral_species",
        "fish_species",
        "biological_name",
        "Biological Name",
        "species_label",
        "Species Label",
    ],

    # ========================================================================
    # OBSERVATION / TEMPORAL
    # ========================================================================

    "observation_date": [
        "observation_date",
        "Observation Date",
        "Observation_Date",
        "ObservationDate",
        "date_observed",
        "Date Observed",
        "DateObserved",
        "survey_date",
        "Survey Date",
        "SurveyDate",
        "date_time",
        "Date_Time",
        "event_date",
        "Event Date",
        "eventDate",
        "EventDate",
        "sampling_date",
        "Sampling Date",
        "SamplingDate",
        "collection_date",
        "Collection Date",
        "CollectionDate",
        "record_date",
        "Record Date",
        "observed_on",
        "Observed On",
        "date_recorded",
        "Date Recorded",
        "survey_datetime",
        "field_date",
        "Field Date",
        "obs_date",
        "Obs Date",
    ],

    # ========================================================================
    # OCEANOGRAPHIC FIELDS
    # ========================================================================

    "depth_meters": [
        "depth_m",
        "Depth_m",
        "Depth (m)",
        "depth_meters",
        "Depth Meters",
        "DepthMeters",
        "depth_metre",
        "depth_meter",
        "sampling_depth",
        "Sampling Depth",
        "SamplingDepth",
        "station_depth",
        "Station Depth",
        "site_depth",
        "Site Depth",
        "observation_depth",
        "Observation Depth",
        "water_depth",
        "Water Depth",
        "WaterDepth",
        "dive_depth",
        "Dive Depth",
        "survey_depth",
        "Survey Depth",
        "bottom_depth",
        "Bottom Depth",
        "depth_in_meters",
        "Depth In Meters",
    ],

    "water_temperature_celsius": [
        "water_temp",
        "Water Temp",
        "WaterTemp",
        "water_temperature",
        "Water Temperature",
        "WaterTemperature",
        "water_temperature_celsius",
        "Water Temperature (C)",
        "Water Temperature Celsius",
        "temp_c",
        "Temp_C",
        "TempC",
        "temperature_c",
        "Temperature_C",
        "TemperatureC",
        "sea_temp",
        "Sea Temp",
        "sea_temperature",
        "Sea Temperature",
        "sea_surface_temperature",
        "Sea Surface Temperature",
        "SST",
        "sst",
        "water_temp_c",
        "WaterTemp_C",
        "ocean_temperature",
        "Ocean Temperature",
        "temp_celsius",
        "Temp (C)",
        "Temperature (C)",
        "recorded_temperature",
        "station_temperature",
    ],

    "salinity_ppt": [
        "salinity",
        "Salinity",
        "SALINITY",
        "salinity_ppt",
        "Salinity (ppt)",
        "Salinity_ppt",
        "salinity_psu",
        "Salinity (psu)",
        "Salinity_PSU",
        "psu",
        "PSU",
        "salt_concentration",
        "Salt Concentration",
        "SaltConcentration",
        "sea_salinity",
        "Sea Salinity",
        "water_salinity",
        "Water Salinity",
        "WaterSalinity",
        "surface_salinity",
        "Surface Salinity",
        "salinity_level",
        "Salinity Level",
        "salinity_value",
        "salinity_reading",
        "station_salinity",
        "sample_salinity",
        "observed_salinity",
        "salinity_ppth",
        "salinity_gkg",
        "salinity_g_kg",
    ],

    # ========================================================================
    # DESCRIPTIVE / METADATA
    # ========================================================================

    "observer_name": [
        "observer",
        "Observer",
        "OBSERVER",
        "recorded_by",
        "Recorded By",
        "RecordedBy",
        "observer_name",
        "Observer Name",
        "ObserverName",
        "collector",
        "Collector",
        "collector_name",
        "Collector Name",
        "surveyor",
        "Surveyor",
        "surveyor_name",
        "Surveyor Name",
        "field_researcher",
        "Field Researcher",
        "researcher_name",
        "Researcher Name",
        "researcher",
        "Researcher",
        "data_collector",
        "Data Collector",
        "survey_conducted_by",
        "Survey Conducted By",
        "logged_by",
        "Logged By",
        "reported_by",
        "Reported By",
        "submitted_by",
        "Submitted By",
        "recorder",
        "Recorder",
    ],

    "location_name": [
        "location",
        "Location",
        "LOCATION",
        "location_name",
        "Location Name",
        "LocationName",
        "site_name",
        "Site Name",
        "SiteName",
        "station_name",
        "Station Name",
        "StationName",
        "sampling_site",
        "Sampling Site",
        "SamplingSite",
        "survey_site",
        "Survey Site",
        "survey_location",
        "Survey Location",
        "locality",
        "Locality",
        "place_name",
        "Place Name",
        "area_name",
        "Area Name",
        "reef_name",
        "Reef Name",
        "monitoring_site",
        "Monitoring Site",
        "field_site",
        "Field Site",
        "observation_site",
        "Observation Site",
    ],
}


# ============================================================================
# AQUALINK MODULE IDENTIFIERS
# ============================================================================

MODULE_OCEANOGRAPHIC: Final[str] = "oceanographic"

MODULE_SPECIES_IDENTIFICATION: Final[str] = (
    "species_identification"
)

MODULE_SPATIAL_MAPPING: Final[str] = "spatial_mapping"


# ============================================================================
# ALL SUPPORTED AQUALINK MODULES
# ============================================================================

ALL_AQUALINK_MODULES: Final[
    tuple[str, ...]
] = (
    MODULE_OCEANOGRAPHIC,
    MODULE_SPECIES_IDENTIFICATION,
    MODULE_SPATIAL_MAPPING,
)


# ============================================================================
# MODULE DISPLAY NAMES
# ============================================================================

MODULE_DISPLAY_NAMES: Final[
    dict[str, str]
] = {
    MODULE_OCEANOGRAPHIC: "Oceanographic",
    MODULE_SPECIES_IDENTIFICATION: "Species Identification",
    MODULE_SPATIAL_MAPPING: "Spatial Mapping",
}


# ============================================================================
# MODULE DESCRIPTIONS
# ============================================================================

MODULE_DESCRIPTIONS: Final[
    dict[str, str]
] = {
    MODULE_OCEANOGRAPHIC: (
        "Analyzes recognized oceanographic measurements "
        "such as depth, water temperature, or salinity."
    ),
    MODULE_SPECIES_IDENTIFICATION: (
        "Uses recognized species or taxonomic information "
        "for biodiversity and species analysis."
    ),
    MODULE_SPATIAL_MAPPING: (
        "Uses geographic coordinates to support spatial "
        "mapping and location-based analysis."
    ),
}


# ============================================================================
# MODULE COMPATIBILITY REQUIREMENTS
# ============================================================================

# Fields that MUST ALL be present for a module.
#
# Spatial Mapping:
#
#     latitude + longitude
#
# Species Identification:
#
#     species_name
#
# Oceanographic:
#
#     no universal ALL requirement because the module can operate with
#     one or more recognized oceanographic measurements.

MODULE_REQUIRED_ALL: Final[
    dict[str, tuple[str, ...]]
] = {
    MODULE_OCEANOGRAPHIC: (),
    MODULE_SPECIES_IDENTIFICATION: (
        "species_name",
    ),
    MODULE_SPATIAL_MAPPING: (
        "latitude",
        "longitude",
    ),
}


# Fields where at least ONE recognized field is sufficient.
#
# Oceanographic:
#
#     depth_meters
#     OR
#     water_temperature_celsius
#     OR
#     salinity_ppt
#
# Species Identification and Spatial Mapping do not require an ANY rule.

MODULE_REQUIRED_ANY: Final[
    dict[str, tuple[str, ...]]
] = {
    MODULE_OCEANOGRAPHIC: (
        "depth_meters",
        "water_temperature_celsius",
        "salinity_ppt",
    ),
    MODULE_SPECIES_IDENTIFICATION: (),
    MODULE_SPATIAL_MAPPING: (),
}


# ============================================================================
# LEGACY GLOBAL REQUIRED / OPTIONAL FIELD LISTS
# ============================================================================

# These lists remain for backward compatibility with existing imports.
#
# IMPORTANT:
#
# They are NOT the authority for overall dataset compatibility.
#
# Module-specific compatibility is determined only by:
#
#     MODULE_REQUIRED_ALL
#     MODULE_REQUIRED_ANY
#
# `observation_date` is intentionally retained in REQUIRED_COLUMNS because
# it remains a canonical required field in the broader schema definition.
#
# It is NOT included in OPTIONAL_COLUMNS because it is not an optional
# canonical field.

REQUIRED_COLUMNS: Final[
    list[str]
] = [
    "latitude",
    "longitude",
    "species_name",
    "observation_date",
]


OPTIONAL_COLUMNS: Final[
    list[str]
] = [
    "depth_meters",
    "water_temperature_celsius",
    "salinity_ppt",
    "observer_name",
    "location_name",
]


# ============================================================================
# SEMANTIC FALSE-POSITIVE PROTECTION
# ============================================================================

# These words change the meaning of an incoming header.
#
# Examples:
#
#     species_id
#     species_count
#     temperature_method
#     location_type
#
# must not automatically map to:
#
#     species_name
#     water_temperature_celsius
#     location_name
#
# Matching logic belongs to compatibility_service.py.

DISQUALIFYING_MODIFIER_WORDS: Final[
    frozenset[str]
] = frozenset(
    {
        # Identifier / categorical modifiers
        "id",
        "type",
        "code",
        "index",
        "key",

        # Quantitative / methodological modifiers
        "count",
        "number",
        "quantity",
        "tally",
        "method",
        "protocol",
        "procedure",
        "technique",
    }
)


# ============================================================================
# CANONICAL VALUE TYPES
# ============================================================================


class CanonicalValueType(str, Enum):
    """Expected logical value type for each canonical field."""

    NUMERIC = "numeric"
    STRING = "string"
    DATETIME = "datetime"


# ============================================================================
# PREPROCESSING POLICY ENUM
# ============================================================================


class PreprocessingPolicy(str, Enum):
    """
    Policy identifiers consumed by preprocessing_service.py.

    These values describe intended behavior only.
    """

    VALIDATE_RANGE_FLAG_INVALID = (
        "validate_range_flag_invalid"
    )

    NORMALIZE_STRING_NEVER_IMPUTE = (
        "normalize_string_never_impute"
    )

    PARSE_DATETIME_FLAG_INVALID = (
        "parse_datetime_flag_invalid"
    )

    NUMERIC_OPTIONAL_REPORT_ONLY = (
        "numeric_optional_report_only"
    )

    NUMERIC_OPTIONAL_CONSERVATIVE_IMPUTE = (
        "numeric_optional_conservative_impute"
    )


# ============================================================================
# CANONICAL FIELD DEFINITIONS
# ============================================================================

CANONICAL_FIELD_DEFINITIONS: Final[
    dict[str, dict[str, object]]
] = {

    # ========================================================================
    # SPATIAL
    # ========================================================================

    "latitude": {
        "required": True,
        "value_type": CanonicalValueType.NUMERIC,
        "valid_range": (-90.0, 90.0),
        "imputation_allowed": False,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.VALIDATE_RANGE_FLAG_INVALID
        ),
    },

    "longitude": {
        "required": True,
        "value_type": CanonicalValueType.NUMERIC,
        "valid_range": (-180.0, 180.0),
        "imputation_allowed": False,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.VALIDATE_RANGE_FLAG_INVALID
        ),
    },

    # ========================================================================
    # SPECIES
    # ========================================================================

    "species_name": {
        "required": True,
        "value_type": CanonicalValueType.STRING,
        "valid_range": None,
        "imputation_allowed": False,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.NORMALIZE_STRING_NEVER_IMPUTE
        ),
    },

    # ========================================================================
    # OBSERVATION / TEMPORAL
    # ========================================================================

    "observation_date": {
        "required": True,
        "value_type": CanonicalValueType.DATETIME,
        "valid_range": None,
        "imputation_allowed": False,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.PARSE_DATETIME_FLAG_INVALID
        ),
    },

    # ========================================================================
    # OCEANOGRAPHIC
    # ========================================================================

    "depth_meters": {
        "required": False,
        "value_type": CanonicalValueType.NUMERIC,
        "valid_range": (0.0, 11_000.0),
        "imputation_allowed": True,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.NUMERIC_OPTIONAL_CONSERVATIVE_IMPUTE
        ),
    },

    "water_temperature_celsius": {
        "required": False,
        "value_type": CanonicalValueType.NUMERIC,
        "valid_range": (-2.0, 40.0),
        "imputation_allowed": True,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.NUMERIC_OPTIONAL_CONSERVATIVE_IMPUTE
        ),
    },

    "salinity_ppt": {
        "required": False,
        "value_type": CanonicalValueType.NUMERIC,
        "valid_range": (0.0, 45.0),
        "imputation_allowed": True,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.NUMERIC_OPTIONAL_CONSERVATIVE_IMPUTE
        ),
    },

    # ========================================================================
    # DESCRIPTIVE METADATA
    # ========================================================================

    "observer_name": {
        "required": False,
        "value_type": CanonicalValueType.STRING,
        "valid_range": None,
        "imputation_allowed": False,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.NORMALIZE_STRING_NEVER_IMPUTE
        ),
    },

    "location_name": {
        "required": False,
        "value_type": CanonicalValueType.STRING,
        "valid_range": None,
        "imputation_allowed": False,
        "may_invent_values": False,
        "preprocessing_policy": (
            PreprocessingPolicy.NORMALIZE_STRING_NEVER_IMPUTE
        ),
    },
}


# ============================================================================
# MISSINGNESS ASSESSMENT LABELS
# ============================================================================


class MissingnessAssessmentLabel(str, Enum):
    """
    Heuristic missingness labels for researcher-facing reporting.

    These labels must never be presented as statistically proven MCAR,
    MAR, or NMAR classifications from a single uploaded dataset.
    """

    OBSERVED_MISSING = (
        "observed_missing"
    )

    HEURISTIC_MCAR_PLAUSIBLE = (
        "heuristic_mcar_plausible"
    )

    HEURISTIC_MAR_PLAUSIBLE = (
        "heuristic_mar_plausible"
    )

    HEURISTIC_NMAR_UNDETERMINABLE = (
        "heuristic_nmar_undeterminable"
    )

    ASSUMPTION_REQUIRED = (
        "assumption_required"
    )


# ============================================================================
# INTELLIGENT COLUMN MATCHING — WORD NORMALIZATION
# ============================================================================

# Shared vocabulary used by compatibility_service.py.
#
# The matching service performs the actual transformation.

COMMON_WORD_NORMALIZATION: Final[
    dict[str, str]
] = {

    # ------------------------------------------------------------------------
    # Temperature
    # ------------------------------------------------------------------------

    "temperature": "temp",
    "temp": "temp",
    "thermal": "temp",
    "celsius": "temp",
    "sst": "temp",

    # ------------------------------------------------------------------------
    # Species
    # ------------------------------------------------------------------------

    "species": "species",
    "organism": "species",
    "taxon": "species",
    "taxonomic": "species",

    # ------------------------------------------------------------------------
    # Scientific / biological
    # ------------------------------------------------------------------------

    "scientific": "scientific",
    "biological": "scientific",

    # ------------------------------------------------------------------------
    # Observation
    # ------------------------------------------------------------------------

    "observation": "observation",
    "detected": "observation",
    "identified": "observation",

    # ------------------------------------------------------------------------
    # Sampling
    # ------------------------------------------------------------------------

    "sampling": "sampling",
    "sample": "sampling",
    "survey": "sampling",
    "surveyed": "sampling",

    # ------------------------------------------------------------------------
    # Latitude
    # ------------------------------------------------------------------------

    "latitude": "latitude",
    "lat": "latitude",
    "Latitude": "latitude",
    "LATITUDE": "latitude",

    # ------------------------------------------------------------------------
    # Longitude
    # ------------------------------------------------------------------------

    "longitude": "longitude",
    "lon": "longitude",
    "long": "longitude",
    "lng": "longitude",
    "Longitude": "longitude",
    "LONGITUDE": "longitude",

    # ------------------------------------------------------------------------
    # Location
    # ------------------------------------------------------------------------

    "location": "location",
    "site": "location",
    "station": "location",
    "locality": "location",
    "place": "location",
    "area": "location",
    "region": "location",

    # ------------------------------------------------------------------------
    # Observer
    # ------------------------------------------------------------------------

    "observer": "observer",
    "collector": "observer",
    "surveyor": "observer",
    "researcher": "observer",
    "recorder": "observer",

    # ------------------------------------------------------------------------
    # Depth
    # ------------------------------------------------------------------------

    "depth": "depth",
    "deep": "depth",

    # ------------------------------------------------------------------------
    # Water
    # ------------------------------------------------------------------------

    "water": "water",
    "sea": "water",
    "ocean": "water",
    "marine": "water",

    # ------------------------------------------------------------------------
    # Salinity
    # ------------------------------------------------------------------------

    "salinity": "salinity",
    "salt": "salinity",
    "saline": "salinity",

    # ------------------------------------------------------------------------
    # Date
    # ------------------------------------------------------------------------

    "date": "date",
    "datetime": "date",
    "timestamp": "date",
    "time": "date",

    # ------------------------------------------------------------------------
    # Coordinates
    # ------------------------------------------------------------------------

    "coordinate": "coordinate",
    "coordinates": "coordinate",
    "coord": "coordinate",
    "gps": "coordinate",
    "wgs84": "coordinate",
    "decimal": "coordinate",
}


# ============================================================================
# HEADER SEPARATORS
# ============================================================================

COMMON_SEPARATOR_CHARACTERS: Final[
    list[str]
] = [
    " ",
    "_",
    "-",
    ".",
    "/",
    "(",
    ")",
    "[",
    "]",
    "{",
    "}",
]


# ============================================================================
# GENERIC STOP WORDS
# ============================================================================

COMMON_STOP_WORDS: Final[
    list[str]
] = [
    "name",
    "value",
    "field",
    "column",
    "record",
    "recorded",
    "observed",
    "measured",
    "primary",
    "secondary",
    "final",
    "data",
    "info",
    "type",
    "label",
    "id",
    "no",
    "number",
    "reading",
    "result",
    "of",
    "the",
    "in",
    "for",
    "at",
]


# ============================================================================
# CANONICAL SCHEMA CONVENIENCE
# ============================================================================

ALL_CANONICAL_COLUMNS: Final[
    tuple[str, ...]
] = tuple(
    COLUMN_ALIASES.keys()
)