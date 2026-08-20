"""
Centralized runtime configuration for the AquaLink backend.

Environment variables are loaded from the project-root `.env` file
and override the defaults defined below.

This module contains runtime configuration only.

Deploy-time constants and schema definitions belong in:

    app.core.constants

Business logic belongs in the appropriate service modules.

AquaLink AI architecture:

    AI #1
        Gemini Schema Assistance
        --------------------------------
        Resolves deterministic compatibility leftovers.

    AI #2
        Gemini Recommendation Assistance
        --------------------------------
        Analyzes completed ingestion results and generates
        dataset-specific researcher recommendations.

Both AI stages are advisory and fail-safe:

    AI error
       ↓
    deterministic pipeline continues

Neither AI stage is allowed to make the dataset-ingestion
pipeline fail.

Large-dataset protection:

    upload size limit
        ↓
    dataset row limit
        ↓
    validation
        ↓
    deterministic ingestion pipeline
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


# ============================================================================
# PROJECT ROOT
# ============================================================================

# AquaLink-Backend/
BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
    .parent
    .parent
)


# ============================================================================
# APPLICATION SETTINGS
# ============================================================================


class Settings(BaseSettings):
    """
    Runtime configuration for the AquaLink backend.

    Configuration sources, in precedence order:

        1. Environment variables
        2. Project-root `.env`
        3. Defaults declared below

    Environment variable names are case-insensitive.
    """

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # =========================================================================
    # APPLICATION METADATA
    # =========================================================================

    PROJECT_NAME: str = Field(
        default="AquaLink Backend API",
        description="Application display name.",
    )

    VERSION: str = Field(
        default="1.0.0",
        description="Application version.",
    )

    ENVIRONMENT: str = Field(
        default="development",
        description=(
            "Runtime environment such as development, testing, "
            "or production."
        ),
    )

    # =========================================================================
    # UPLOAD / DATASET CONSTRAINTS
    # =========================================================================

    MAX_UPLOAD_SIZE_MB: int = Field(
        default=512,
        ge=1,
        le=4096,
        description=(
            "Maximum allowed uploaded dataset file size in megabytes. "
            "The upload service enforces this limit while streaming the "
            "uploaded file to temporary storage."
        ),
    )

    MAX_DATASET_ROWS: int = Field(
        default=1_000_000,
        ge=1_000,
        le=10_000_000,
        description=(
            "Maximum number of rows permitted for an AquaLink dataset "
            "ingestion run. The validation service enforces this limit "
            "after the dataset has been parsed."
        ),
    )

    # -------------------------------------------------------------------------
    # Backward-compatible configuration field
    # -------------------------------------------------------------------------
    #
    # The upload service currently validates extensions against:
    #
    #     constants.SUPPORTED_DATASET_EXTENSIONS
    #
    # This field is intentionally retained so existing configuration/imports
    # do not break.
    #
    ALLOWED_FILE_TYPES: list[str] = Field(
        default=[
            ".csv",
            ".xlsx",
            ".xls",
        ],
        description=(
            "Permitted file extensions for dataset uploads."
        ),
    )

    TEMP_UPLOAD_DIR: Path = Field(
        default=BASE_DIR / "app" / "temp",
        description=(
            "Temporary directory used to persist uploaded datasets "
            "before pipeline processing."
        ),
    )

    # =========================================================================
    # SHARED GEMINI CONFIGURATION
    # =========================================================================

    # One API key intentionally serves both advisory AI stages.
    #
    # AI #1 -> schema assistance
    # AI #2 -> researcher recommendations
    #
    # Keeping one key avoids unnecessary configuration duplication.
    GEMINI_API_KEY: str | None = Field(
        default=None,
        description=(
            "Google Gemini API key shared by the advisory AI services."
        ),
    )

    # =========================================================================
    # AI #1 — SCHEMA ASSISTANCE
    # =========================================================================

    GEMINI_MODEL: str = Field(
        default="gemini-3.5-flash-lite",
        description=(
            "Gemini model used for unresolved-column schema assistance."
        ),
    )

    GEMINI_TIMEOUT_SECONDS: float = Field(
        default=10.0,
        ge=1.0,
        le=60.0,
        description=(
            "Maximum time allowed for one Gemini schema-assistance request."
        ),
    )

    ENABLE_AI_SCHEMA_ASSISTANCE: bool = Field(
        default=False,
        description=(
            "Enable advisory Gemini schema assistance for unresolved columns."
        ),
    )

    # =========================================================================
    # AI #2 — RESEARCHER RECOMMENDATIONS
    # =========================================================================

    GEMINI_RECOMMENDATION_MODEL: str = Field(
        default="gemini-3.5-flash-lite",
        description=(
            "Gemini model used to generate dataset-specific researcher "
            "recommendations after ingestion."
        ),
    )

    GEMINI_RECOMMENDATION_TIMEOUT_SECONDS: float = Field(
        default=10.0,
        ge=1.0,
        le=60.0,
        description=(
            "Maximum time allowed for one Gemini recommendation request."
        ),
    )

    ENABLE_AI_RECOMMENDATIONS: bool = Field(
        default=False,
        description=(
            "Enable advisory AI-generated researcher recommendations."
        ),
    )

    # -------------------------------------------------------------------------
    # Recommendation quantity policy
    # -------------------------------------------------------------------------

    MIN_AI_RECOMMENDATIONS: int = Field(
        default=3,
        ge=3,
        le=4,
        description=(
            "Minimum number of useful recommendations requested from AI #2."
        ),
    )

    MAX_AI_RECOMMENDATIONS: int = Field(
        default=4,
        ge=3,
        le=4,
        description=(
            "Maximum number of useful recommendations allowed from AI #2."
        ),
    )

    # =========================================================================
    # CROSS-FIELD VALIDATION
    # =========================================================================

    @model_validator(mode="after")
    def validate_recommendation_bounds(self) -> "Settings":
        """
        Ensure recommendation quantity settings remain logically consistent.

        Application policy:

            3 <= MIN_AI_RECOMMENDATIONS
            <= MAX_AI_RECOMMENDATIONS
            <= 4
        """

        if (
            self.MIN_AI_RECOMMENDATIONS
            > self.MAX_AI_RECOMMENDATIONS
        ):
            raise ValueError(
                "MIN_AI_RECOMMENDATIONS cannot be greater than "
                "MAX_AI_RECOMMENDATIONS."
            )

        return self


# ============================================================================
# CACHED SETTINGS FACTORY
# ============================================================================


@lru_cache
def get_settings() -> Settings:
    """
    Return the cached Settings instance.

    Configuration is loaded once per process and reused by the
    application and all services.
    """

    return Settings()


# ============================================================================
# SHARED SETTINGS INSTANCE
# ============================================================================

# Existing services import this object directly:
#
#     from app.core.config import settings
#
# Keep this public instance to preserve the existing import contract.
settings = get_settings()