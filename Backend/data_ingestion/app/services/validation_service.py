"""
Validation service.

Reads an uploaded dataset (CSV, XLSX, or XLS) and produces:

    1. DatasetValidationResult
       Describes the dataset's basic structural state.

    2. pandas.DataFrame
       The parsed dataset, retained for downstream pipeline stages.

Responsibilities:

    - Read CSV / XLSX / XLS files.
    - Detect uploaded file type.
    - Determine row and column counts.
    - Enforce the configured maximum dataset-row limit.
    - Detect duplicate column headers.
    - Detect blank column headers.
    - Detect basic column data types.
    - Calculate per-column missing-value statistics.
    - Return the parsed DataFrame for downstream processing.

This service does NOT:

    - clean data
    - rename columns
    - drop rows
    - drop columns
    - impute missing values
    - perform compatibility matching
    - perform fuzzy/AI schema matching
    - calculate dataset quality scores
    - perform statistical analysis
    - generate summaries
    - determine module availability

Those responsibilities belong to downstream services.

Pipeline position:

    upload_service
          ↓
    validation_service
          ↓
    compatibility_service
          ↓
    AI #1 schema assistance
          ↓
    preprocessing_service
          ↓
    summary / quality analysis
          ↓
    deterministic visualizations
          ↓
    AI #2 recommendations
          ↓
    final API response

Large-dataset policy:

    upload size limit
          ↓
    dataset parsing
          ↓
    maximum row-count guard
          ↓
    structural validation
          ↓
    deterministic compatibility

The DataFrame remains part of the return contract because the existing
orchestration layer requires the parsed dataset for downstream processing.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.core.config import settings
from app.schemas.validation import (
    ColumnValidationResult,
    DatasetValidationResult,
)
from app.services.upload_service import SavedUpload


# ============================================================================
# CONFIGURATION
# ============================================================================

# This fallback keeps the service backward-compatible even if the new
# configuration field has not yet been added to Settings.
#
# Recommended production configuration:
#
#     MAX_DATASET_ROWS=1000000
#
# The current 75K+ row testing phase is safely below this limit.
_DEFAULT_MAX_DATASET_ROWS = 1_000_000


# ============================================================================
# EXCEPTIONS
# ============================================================================


class DatasetNotFoundError(Exception):
    """Raised when the saved dataset file cannot be found on disk."""


class DatasetReadError(Exception):
    """
    Raised when the dataset cannot be parsed or exceeds the configured
    dataset-row limit.
    """


# ============================================================================
# CONFIGURATION HELPERS
# ============================================================================


def _get_max_dataset_rows() -> int:
    """
    Resolve the maximum allowed dataset row count.

    The preferred source is:

        settings.MAX_DATASET_ROWS

    A bounded fallback is used temporarily so that this validation service
    remains compatible with the current Settings model during the migration
    to large-dataset support.

    Returns:
        Positive maximum number of dataset rows allowed.
    """

    try:

        configured = int(
            getattr(
                settings,
                "MAX_DATASET_ROWS",
                _DEFAULT_MAX_DATASET_ROWS,
            )
        )

    except (
        TypeError,
        ValueError,
    ):

        configured = _DEFAULT_MAX_DATASET_ROWS

    return max(
        1,
        configured,
    )


# ============================================================================
# STEP 1 — FILE TYPE DETECTION
# ============================================================================


def _detect_file_type(
    stored_path: Path,
) -> str:
    """
    Detect the dataset file type from its extension.

    Args:
        stored_path:
            Path to the saved dataset file.

    Returns:
        File extension without the leading dot.

        Examples:
            .csv  -> csv
            .xlsx -> xlsx
            .xls  -> xls
    """

    return (
        stored_path.suffix
        .lower()
        .lstrip(".")
    )


# ============================================================================
# STEP 2 — DATASET READING
# ============================================================================


def _read_dataset(
    stored_path: Path,
    file_type: str,
) -> pd.DataFrame:
    """
    Read a dataset into a pandas DataFrame.

    No cleaning or transformation is performed here.

    Pandas is used only to parse the uploaded file so that the validation
    stage can inspect its structure.

    Args:
        stored_path:
            Path to the saved dataset.

        file_type:
            Detected file type.

    Returns:
        Parsed pandas DataFrame.

    Raises:
        DatasetReadError:
            If the file cannot be parsed.
    """

    try:

        if file_type == "csv":

            return pd.read_csv(
                stored_path
            )

        if file_type in (
            "xlsx",
            "xls",
        ):

            return pd.read_excel(
                stored_path
            )

        raise DatasetReadError(
            f"Cannot read unsupported file type '{file_type}'."
        )

    except DatasetReadError:
        raise

    except pd.errors.EmptyDataError as exc:

        raise DatasetReadError(
            "Uploaded dataset is empty and contains no readable data."
        ) from exc

    except (
        pd.errors.ParserError,
        ValueError,
        UnicodeDecodeError,
    ) as exc:

        raise DatasetReadError(
            f"Failed to parse dataset: {exc}"
        ) from exc

    except Exception as exc:

        raise DatasetReadError(
            f"Failed to read dataset: {exc}"
        ) from exc


# ============================================================================
# STEP 3 — RAW HEADER READING
# ============================================================================


def _read_raw_headers(
    stored_path: Path,
    file_type: str,
) -> list[str]:
    """
    Read the original header row before pandas column-name mangling.

    This is important because pandas can alter duplicate column names
    during parsing.

    Example:

        name
        name

    can become internally:

        name
        name.1

    Therefore duplicate and blank-header detection is performed separately
    using the original first row.

    Args:
        stored_path:
            Path to the saved dataset.

        file_type:
            Detected file type.

    Returns:
        Raw header values in their original order.

    Raises:
        DatasetReadError:
            If the header row cannot be read.
    """

    try:

        if file_type == "csv":

            header_row = pd.read_csv(
                stored_path,
                header=None,
                nrows=1,
            )

        elif file_type in (
            "xlsx",
            "xls",
        ):

            header_row = pd.read_excel(
                stored_path,
                header=None,
                nrows=1,
            )

        else:

            raise DatasetReadError(
                f"Cannot read unsupported file type '{file_type}'."
            )

    except DatasetReadError:
        raise

    except (
        pd.errors.EmptyDataError,
        ValueError,
        UnicodeDecodeError,
    ) as exc:

        raise DatasetReadError(
            f"Failed to read dataset headers: {exc}"
        ) from exc

    except Exception as exc:

        raise DatasetReadError(
            f"Failed to read dataset headers: {exc}"
        ) from exc

    if header_row.empty:
        return []

    return [
        str(value).strip()
        for value
        in header_row.iloc[0].tolist()
    ]


# ============================================================================
# STEP 4 — DUPLICATE HEADER DETECTION
# ============================================================================


def _detect_duplicate_columns(
    raw_headers: list[str],
) -> list[str]:
    """
    Detect column headers that appear more than once.

    Matching is performed after surrounding whitespace is removed.

    Args:
        raw_headers:
            Raw dataset headers.

    Returns:
        Sorted list of duplicated header names.
    """

    seen: set[str] = set()
    duplicates: set[str] = set()

    for header in raw_headers:

        normalized_header = header.strip()

        if normalized_header in seen:
            duplicates.add(
                normalized_header
            )

        seen.add(
            normalized_header
        )

    return sorted(
        duplicates
    )


# ============================================================================
# STEP 5 — BLANK HEADER DETECTION
# ============================================================================


def _detect_blank_columns(
    raw_headers: list[str],
) -> list[str]:
    """
    Detect blank column headers.

    A blank header contains no characters after whitespace is removed.

    Args:
        raw_headers:
            Raw dataset headers.

    Returns:
        Blank headers in their original order.
    """

    return [
        header
        for header in raw_headers
        if not header.strip()
    ]


# ============================================================================
# STEP 6 — DATA TYPE STANDARDIZATION
# ============================================================================


def _standardize_data_type(
    column: pd.Series,
) -> str:
    """
    Convert a pandas dtype into AquaLink's high-level type vocabulary.

    Possible results:

        numeric
        categorical
        datetime
        boolean
        text
        unknown

    This function is descriptive only.

    No type conversion is performed.
    """

    if pd.api.types.is_bool_dtype(
        column
    ):

        return "boolean"

    if pd.api.types.is_datetime64_any_dtype(
        column
    ):

        return "datetime"

    if pd.api.types.is_numeric_dtype(
        column
    ):

        return "numeric"

    if isinstance(
        column.dtype,
        pd.CategoricalDtype,
    ):

        return "categorical"

    if (
        pd.api.types.is_object_dtype(
            column
        )
        or pd.api.types.is_string_dtype(
            column
        )
    ):

        return "text"

    return "unknown"


# ============================================================================
# STEP 7 — COLUMN STATISTICS
# ============================================================================


def _compute_column_stats(
    dataframe: pd.DataFrame,
) -> list[ColumnValidationResult]:
    """
    Compute structural statistics for every parsed DataFrame column.

    Calculated information:

        - original parsed column name
        - standardized data type
        - missing-value count
        - missing-value percentage
        - whether missing values exist

    No values are modified.

    The missing-value matrix is calculated once for the whole DataFrame rather
    than repeatedly calling Series.isna() for every column. This is more
    efficient for large datasets.

    Args:
        dataframe:
            Parsed dataset.

    Returns:
        One ColumnValidationResult for every DataFrame column.
    """

    total_rows = len(
        dataframe
    )

    # Calculate missing counts once.
    missing_counts = (
        dataframe.isna()
        .sum()
    )

    results: list[
        ColumnValidationResult
    ] = []

    for column_name in dataframe.columns:

        column = dataframe[
            column_name
        ]

        missing_count = int(
            missing_counts[
                column_name
            ]
        )

        missing_percentage = (
            (
                missing_count
                / total_rows
            )
            * 100.0
            if total_rows > 0
            else 0.0
        )

        results.append(
            ColumnValidationResult(
                column_name=str(
                    column_name
                ),
                data_type=_standardize_data_type(
                    column
                ),
                missing_count=missing_count,
                missing_percentage=missing_percentage,
                has_missing_values=(
                    missing_count > 0
                ),
            )
        )

    return results


# ============================================================================
# STEP 8 — ROW LIMIT VALIDATION
# ============================================================================


def _validate_row_count(
    dataframe: pd.DataFrame,
) -> None:
    """
    Enforce the configured maximum dataset row count.

    This check occurs immediately after parsing and before expensive
    per-column validation calculations.

    IMPORTANT:

        The DataFrame has already been parsed because the current AquaLink
        pipeline requires the full DataFrame for downstream compatibility,
        preprocessing, and AI #1 sample extraction.

        Therefore this is a policy/abuse guard, not a true streaming
        out-of-core parser.

    Args:
        dataframe:
            Parsed dataset.

    Raises:
        DatasetReadError:
            If the dataset exceeds MAX_DATASET_ROWS.
    """

    max_rows = _get_max_dataset_rows()

    total_rows = len(
        dataframe
    )

    if total_rows > max_rows:

        raise DatasetReadError(
            (
                f"Dataset contains {total_rows:,} row(s), which exceeds "
                f"the maximum allowed dataset size of {max_rows:,} row(s)."
            )
        )


# ============================================================================
# STEP 9 — PUBLIC VALIDATION ENTRY POINT
# ============================================================================


def validate_dataset(
    saved_upload: SavedUpload,
) -> tuple[
    DatasetValidationResult,
    pd.DataFrame,
]:
    """
    Validate a saved dataset upload.

    Returns BOTH:

        DatasetValidationResult
        pandas.DataFrame

    This return contract is intentionally preserved because the current
    orchestration layer needs the parsed DataFrame for downstream operations
    such as:

        - deterministic compatibility
        - AI #1 sample-value extraction
        - preprocessing
        - visualization generation

    Validation itself does not modify the DataFrame.

    A dataset is structurally valid when:

        total_rows > 0
        AND
        total_columns > 0

    Duplicate and blank headers are reported but do not independently make
    the dataset invalid at this stage.

    Large-dataset protection:

        The configured MAX_DATASET_ROWS limit is enforced before per-column
        statistics are calculated.

    Args:
        saved_upload:
            Result returned by upload_service.save_uploaded_dataset().

    Returns:
        (
            DatasetValidationResult,
            pandas.DataFrame,
        )

    Raises:
        DatasetNotFoundError:
            If the saved file does not exist.

        DatasetReadError:
            If the dataset cannot be parsed or exceeds the configured
            row-count limit.
    """

    # ------------------------------------------------------------------------
    # 1. Resolve saved dataset path.
    # ------------------------------------------------------------------------

    stored_path = (
        saved_upload.stored_path
    )

    if not stored_path.exists():

        raise DatasetNotFoundError(
            f"Dataset file not found: {stored_path}"
        )

    if not stored_path.is_file():

        raise DatasetNotFoundError(
            f"Saved dataset path is not a file: {stored_path}"
        )

    # ------------------------------------------------------------------------
    # 2. Detect file type.
    # ------------------------------------------------------------------------

    file_type = _detect_file_type(
        stored_path
    )

    # ------------------------------------------------------------------------
    # 3. Read raw headers.
    #
    # Kept separate from DataFrame parsing because pandas may alter duplicate
    # column names internally.
    # ------------------------------------------------------------------------

    raw_headers = _read_raw_headers(
        stored_path=stored_path,
        file_type=file_type,
    )

    # ------------------------------------------------------------------------
    # 4. Detect raw header issues.
    #
    # Do this before downstream processing so the validation result retains
    # the original structural information.
    # ------------------------------------------------------------------------

    duplicate_columns = (
        _detect_duplicate_columns(
            raw_headers
        )
    )

    blank_columns = (
        _detect_blank_columns(
            raw_headers
        )
    )

    # ------------------------------------------------------------------------
    # 5. Read the actual dataset.
    # ------------------------------------------------------------------------

    dataframe = _read_dataset(
        stored_path=stored_path,
        file_type=file_type,
    )

    # ------------------------------------------------------------------------
    # 6. Measure basic structure.
    # ------------------------------------------------------------------------

    total_rows = len(
        dataframe
    )

    total_columns = len(
        dataframe.columns
    )

    # ------------------------------------------------------------------------
    # 7. Enforce large-dataset row policy.
    #
    # This intentionally happens BEFORE the per-column statistics stage.
    # ------------------------------------------------------------------------

    _validate_row_count(
        dataframe
    )

    # ------------------------------------------------------------------------
    # 8. Determine structural validity.
    # ------------------------------------------------------------------------

    is_valid = (
        total_rows > 0
        and total_columns > 0
    )

    # ------------------------------------------------------------------------
    # 9. Compute column statistics.
    # ------------------------------------------------------------------------

    column_results = (
        _compute_column_stats(
            dataframe
        )
    )

    # ------------------------------------------------------------------------
    # 10. Build validation contract.
    # ------------------------------------------------------------------------

    validation_result = (
        DatasetValidationResult(
            filename=(
                saved_upload.original_filename
            ),
            total_rows=total_rows,
            total_columns=total_columns,
            is_valid=is_valid,
            duplicate_columns=(
                duplicate_columns
            ),
            blank_columns=(
                blank_columns
            ),
            detected_file_type=file_type,
            columns=column_results,
        )
    )

    # ------------------------------------------------------------------------
    # 11. Preserve the existing pipeline contract.
    #
    # The DataFrame MUST remain available to downstream stages.
    # ------------------------------------------------------------------------

    return (
        validation_result,
        dataframe,
    )