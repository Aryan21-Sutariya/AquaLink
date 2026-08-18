"""
AquaLink dataset preprocessing service.

This service performs deterministic, compatibility-approved preprocessing
after the schema/module compatibility stage has completed.

Pipeline position

    validation_service
          ↓
    compatibility_service
          ↓
    optional AI #1 schema assistance
          ↓
    Python verification gate
          ↓
    preprocessing_service
          ↓
    summary_service
          ↓
    visualization_service
          ↓
    AI #2 recommendation service


Responsibilities

    - Apply compatibility-approved canonical column names.
    - Preserve unresolved/unknown columns.
    - Trim text values.
    - Convert whitespace-only strings to missing values.
    - Remove exact duplicate rows.
    - Remove completely empty rows.
    - Remove completely empty columns.
    - Safely convert supported canonical datatypes.
    - Handle messy canonical numeric/date values at cell level.
    - Apply only explicitly permitted missing-value policies.
    - Never invent values for protected fields.
    - Produce deterministic preprocessing metadata.


Important design rules

1. Compatibility decisions belong exclusively to compatibility_service.py.

2. This service MUST NOT reinterpret compatibility decisions.

3. Unknown columns are preserved as research variables unless they become
   completely empty and are removed by the explicit empty-column policy.

4. String/categorical fields are NEVER automatically imputed.

5. Critical identity, spatial, biological, and temporal fields are never
   automatically imputed.

6. Numeric imputation is allowed only for canonical fields whose centralized
   constants policy explicitly permits it.

7. The centralized policy in:

       app.core.constants.CANONICAL_FIELD_DEFINITIONS

   is the authoritative preprocessing policy.

8. This service never calls AI, reads files, decides module availability,
   calculates quality scores, or performs statistical analysis.

9. A preprocessing failure must be explicit rather than silently fabricating
   scientific information.

10. Invalid individual canonical values are converted to missing values when
    the target datatype conversion is otherwise supported. One bad value
    MUST NOT cause an entire valid canonical column to remain as text.

11. No arbitrary unit conversion or scientific estimation is performed.


Production safety

    preserve source information
            +
    apply deterministic transformations
            +
    reject unsafe mappings
            +
    convert invalid individual values to missing
            +
    never fabricate unsupported scientific values

This is designed for messy real-world marine datasets containing:

    - inconsistent whitespace;
    - mixed numeric/text representations;
    - heterogeneous date formats;
    - partially populated metadata;
    - duplicate records;
    - empty rows/columns;
    - unresolved research variables;
    - malformed individual observations.
"""

from __future__ import annotations

import re
from typing import Final

import pandas as pd

from app.core import constants
from app.schemas.compatibility import (
    CompatibilityResult,
    DetectedColumn,
)
from app.schemas.preprocessing import (
    ColumnPreprocessingResult,
    PreprocessingResult,
)
from app.schemas.validation import DatasetValidationResult


# ============================================================================
# CENTRALIZED POLICY DERIVATION
# ============================================================================

# The authoritative preprocessing policy lives in constants.py.
#
# These sets are only derived runtime views and MUST NOT become an independent
# schema policy.

_NUMERIC_CANONICAL_COLUMNS: Final[frozenset[str]] = frozenset(
    canonical_name
    for canonical_name, definition
    in constants.CANONICAL_FIELD_DEFINITIONS.items()
    if definition.get("value_type")
    == constants.CanonicalValueType.NUMERIC
)


_DATETIME_CANONICAL_COLUMNS: Final[frozenset[str]] = frozenset(
    canonical_name
    for canonical_name, definition
    in constants.CANONICAL_FIELD_DEFINITIONS.items()
    if definition.get("value_type")
    == constants.CanonicalValueType.DATETIME
)


_STRING_CANONICAL_COLUMNS: Final[frozenset[str]] = frozenset(
    canonical_name
    for canonical_name, definition
    in constants.CANONICAL_FIELD_DEFINITIONS.items()
    if definition.get("value_type")
    == constants.CanonicalValueType.STRING
)


_NON_IMPUTABLE_CANONICAL_COLUMNS: Final[frozenset[str]] = frozenset(
    canonical_name
    for canonical_name, definition
    in constants.CANONICAL_FIELD_DEFINITIONS.items()
    if not bool(
        definition.get(
            "imputation_allowed",
            False,
        )
    )
)


_NUMERIC_IMPUTATION_COLUMNS: Final[frozenset[str]] = frozenset(
    canonical_name
    for canonical_name, definition
    in constants.CANONICAL_FIELD_DEFINITIONS.items()
    if (
        definition.get("value_type")
        == constants.CanonicalValueType.NUMERIC
        and bool(
            definition.get(
                "imputation_allowed",
                False,
            )
        )
    )
)


# String imputation is deliberately disabled.
#
# Even if a future string field becomes eligible for imputation in
# constants.py, this service will not silently mode-fill it.

_STRING_IMPUTATION_COLUMNS: Final[frozenset[str]] = frozenset()


# ============================================================================
# MESSY VALUE NORMALIZATION
# ============================================================================

# Only conservative characters/suffixes are removed from numeric canonical
# fields. This is NOT a general-purpose scientific unit conversion engine.

_NUMERIC_NULL_STRINGS: Final[frozenset[str]] = frozenset(
    {
        "",
        "na",
        "n/a",
        "nan",
        "null",
        "none",
        "missing",
        "unknown",
        "-",
        "--",
        "not available",
        "not applicable",
        "not_available",
        "not_applicable",
    }
)


# Common field-specific textual suffixes that represent the expected logical
# unit. These are only formatting cleanup, not unit conversion.
_NUMERIC_FIELD_SUFFIXES: Final[dict[str, tuple[str, ...]]] = {
    "depth_meters": (
        "meters",
        "meter",
        "metres",
        "metre",
        "m",
    ),
    "water_temperature_celsius": (
        "celsius",
        "degree celsius",
        "degrees celsius",
        "deg c",
        "°c",
        "c",
    ),
    "salinity_ppt": (
        "psu",
        "ppt",
        "p.s.u.",
    ),
}


_NUMERIC_CLEANING_REGEX: Final[re.Pattern[str]] = re.compile(
    r"^[\s]+|[\s]+$"
)


# ============================================================================
# COLUMN NAME STANDARDIZATION
# ============================================================================


def _build_column_rename_map(
    detected_columns: list[DetectedColumn],
) -> dict[str, str]:
    """
    Build the final column rename mapping from the verified compatibility
    result.

    Known source columns:

        original_name -> canonical field

    Unknown source columns:

        original_name -> stripped original_name

    Compatibility is NOT re-evaluated here.
    """

    rename_map: dict[str, str] = {}

    for detected in detected_columns:

        original_name = str(
            detected.original_name
        )

        stripped_name = original_name.strip()

        if detected.detected_as == "unknown":
            rename_map[original_name] = stripped_name
        else:
            rename_map[original_name] = (
                str(
                    detected.detected_as
                ).strip()
            )

    return rename_map


def _validate_unique_column_names(
    dataframe: pd.DataFrame,
) -> None:
    """
    Reject duplicate final column names after standardization.

    This is a final defensive barrier against two source columns becoming
    the same output field.
    """

    duplicated_columns = (
        dataframe.columns[
            dataframe.columns.duplicated(
                keep=False
            )
        ]
        .tolist()
    )

    if not duplicated_columns:
        return

    duplicated_columns = list(
        dict.fromkeys(
            str(column)
            for column in duplicated_columns
        )
    )

    raise ValueError(
        "Duplicate column names detected after standardization: "
        f"{duplicated_columns}. "
        "Preprocessing cannot safely continue because multiple source "
        "columns would refer to the same final field."
    )


# ============================================================================
# TYPE HELPERS
# ============================================================================


def _is_text_column(
    column: pd.Series,
) -> bool:
    """
    Return True when a Series is object/string-like.
    """

    return (
        pd.api.types.is_object_dtype(column)
        or pd.api.types.is_string_dtype(column)
    )


# ============================================================================
# STRING CLEANING
# ============================================================================


def _trim_string_values(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, set[str]]:
    """
    Trim leading/trailing whitespace from text values.

    Whitespace-only strings become missing values.

    No string values are imputed.
    """

    trimmed_columns: set[str] = set()

    for column_name in dataframe.columns:

        column = dataframe[column_name]

        if not _is_text_column(column):
            continue

        cleaned = column.map(
            lambda value: (
                value.strip() or None
                if isinstance(value, str)
                else value
            )
        )

        if not cleaned.equals(column):
            trimmed_columns.add(
                column_name
            )

        dataframe[column_name] = cleaned

    return (
        dataframe,
        trimmed_columns,
    )


# ============================================================================
# DUPLICATE / EMPTY DATA REMOVAL
# ============================================================================


def _remove_duplicate_rows(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, int]:
    """
    Remove exact duplicate rows only.

    No fuzzy matching, domain-specific identity matching, or key-based
    duplicate detection is performed here.
    """

    rows_before = len(dataframe)

    cleaned = dataframe.drop_duplicates(
        ignore_index=True
    )

    rows_removed = (
        rows_before
        - len(cleaned)
    )

    return (
        cleaned,
        rows_removed,
    )


def _remove_empty_rows(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, int]:
    """
    Remove rows where every field is missing.
    """

    rows_before = len(dataframe)

    cleaned = (
        dataframe
        .dropna(
            how="all"
        )
        .reset_index(
            drop=True
        )
    )

    rows_removed = (
        rows_before
        - len(cleaned)
    )

    return (
        cleaned,
        rows_removed,
    )


def _remove_empty_columns(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, list[str]]:
    """
    Remove columns where every value is missing.

    A completely empty field contains no usable information and is safe to
    remove from the processed dataset.
    """

    empty_columns = [
        str(column_name)
        for column_name in dataframe.columns
        if dataframe[column_name].isna().all()
    ]

    if not empty_columns:
        return (
            dataframe,
            [],
        )

    cleaned = dataframe.drop(
        columns=empty_columns
    )

    return (
        cleaned,
        empty_columns,
    )


# ============================================================================
# DATATYPE CONVERSION HELPERS
# ============================================================================


def _normalize_numeric_text(
    value: object,
    canonical_name: str,
) -> object:
    """
    Perform conservative textual cleanup before numeric conversion.

    Supported cleanup:

        - surrounding whitespace;
        - common missing-value strings;
        - commas used as thousands separators;
        - expected field-specific unit suffixes.

    This function DOES NOT:

        - perform scientific unit conversion;
        - guess units;
        - estimate missing values;
        - alter unknown columns.
    """

    if value is None:
        return None

    if isinstance(value, str):

        text = value.strip()

        if not text:
            return None

        lowered = text.lower()

        if lowered in _NUMERIC_NULL_STRINGS:
            return None

        # Remove thousands separators only when the remaining representation
        # can still be interpreted as a conventional numeric value.
        text = text.replace(",", "")

        # Remove field-specific expected suffixes.
        suffixes = _NUMERIC_FIELD_SUFFIXES.get(
            canonical_name,
            (),
        )

        lowered_text = text.lower()

        for suffix in suffixes:

            suffix_lower = suffix.lower()

            if lowered_text.endswith(
                suffix_lower
            ):

                candidate = text[
                    : -len(suffix)
                ].strip()

                if candidate:
                    text = candidate

                break

        # Collapse surrounding whitespace after suffix removal.
        text = _NUMERIC_CLEANING_REGEX.sub(
            "",
            text,
        )

        return text

    return value


def _coerce_numeric_column(
    column: pd.Series,
    canonical_name: str,
) -> tuple[pd.Series, bool]:
    """
    Coerce a canonical numeric column at cell level.

    Valid values become numeric.

    Invalid non-null values become NaN.

    Existing numeric values are preserved.

    Returns:

        converted_column,
        whether the datatype effectively changed
    """

    if pd.api.types.is_numeric_dtype(column):
        return (
            column,
            False,
        )

    normalized = column.map(
        lambda value: _normalize_numeric_text(
            value,
            canonical_name,
        )
    )

    numeric = pd.to_numeric(
        normalized,
        errors="coerce",
    )

    changed = not pd.api.types.is_numeric_dtype(
        column
    )

    return (
        numeric,
        changed,
    )


def _coerce_datetime_column(
    column: pd.Series,
) -> tuple[pd.Series, bool]:
    """
    Coerce a canonical datetime column at cell level.

    Valid date representations become pandas datetime values.

    Invalid non-null values become NaT.

    Mixed date formats are supported.
    """

    if pd.api.types.is_datetime64_any_dtype(
        column
    ):
        return (
            column,
            False,
        )

    parsed = _try_parse_as_datetime(
        column
    )

    return (
        parsed,
        True,
    )


def _try_parse_as_datetime(
    column: pd.Series,
) -> pd.Series:
    """
    Parse a Series as datetime.

    Invalid values become NaT.

    Mixed-format parsing is attempted first for heterogeneous
    real-world research datasets.
    """

    try:

        return pd.to_datetime(
            column,
            errors="coerce",
            format="mixed",
        )

    except (
        TypeError,
        ValueError,
    ):

        return pd.to_datetime(
            column,
            errors="coerce",
        )


def _count_newly_invalid_values(
    original_column: pd.Series,
    converted_column: pd.Series,
) -> int:
    """
    Count non-null source values that became missing during conversion.

    This is useful internally for understanding conversion impact.

    The current public preprocessing schema does not expose a dedicated
    conversion-loss field, so this value is not inserted into unrelated
    metadata fields.
    """

    original_non_null = original_column.notna()

    converted_missing = converted_column.isna()

    return int(
        (original_non_null & converted_missing).sum()
    )


# ============================================================================
# DATATYPE CONVERSION
# ============================================================================


def _convert_safe_datatypes(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, set[str]]:
    """
    Safely convert supported canonical fields.

    Conversion policy
    -----------------

    Canonical numeric fields:
        valid cells -> numeric
        invalid cells -> NaN

    Canonical datetime fields:
        valid cells -> datetime
        invalid cells -> NaT

    Canonical string fields:
        no datatype coercion

    Unknown columns:
        no datatype coercion

    IMPORTANT:

    A single malformed value MUST NOT prevent an otherwise valid canonical
    column from becoming usable for downstream modules.

    Example:

        ["12.4", "14.1", "bad", "16.8"]

    becomes:

        [12.4, 14.1, NaN, 16.8]

    rather than remaining an entire text column.
    """

    converted_columns: set[str] = set()

    for column_name in dataframe.columns:

        column = dataframe[column_name]

        # ====================================================================
        # DATETIME CANONICAL FIELDS
        # ====================================================================

        if column_name in _DATETIME_CANONICAL_COLUMNS:

            original_column = column.copy()

            converted, changed = (
                _coerce_datetime_column(
                    column
                )
            )

            if changed:
                dataframe[column_name] = converted

                converted_columns.add(
                    column_name
                )

            # Do not use `_count_newly_invalid_values()` to overwrite any
            # public metadata field. The existing Pydantic contract does not
            # define a conversion-loss field.
            #
            # Missing values produced by invalid dates are intentionally
            # represented by `remaining_missing_values`.

            _ = original_column

            continue

        # ====================================================================
        # NUMERIC CANONICAL FIELDS
        # ====================================================================

        if column_name in _NUMERIC_CANONICAL_COLUMNS:

            converted, changed = (
                _coerce_numeric_column(
                    column=column,
                    canonical_name=column_name,
                )
            )

            if changed:
                dataframe[column_name] = converted

                converted_columns.add(
                    column_name
                )

            continue

        # ====================================================================
        # STRING CANONICAL FIELDS
        #
        # String values remain strings. No coercion is performed.
        # ====================================================================

        if column_name in _STRING_CANONICAL_COLUMNS:
            continue

        # ====================================================================
        # UNKNOWN RESEARCH VARIABLES
        #
        # Preserve source datatype exactly.
        # ====================================================================

        continue

    return (
        dataframe,
        converted_columns,
    )


# ============================================================================
# MISSING VALUE HANDLING
# ============================================================================


def _fill_missing_values(
    dataframe: pd.DataFrame,
) -> tuple[
    pd.DataFrame,
    dict[str, int],
    set[str],
]:
    """
    Apply only explicitly permitted deterministic missing-value handling.

    Policy
    ------

    1. Unknown columns:
           preserve missing values.

    2. Canonical fields with imputation_allowed=False:
           preserve missing values.

    3. Canonical numeric fields with imputation_allowed=True:
           conservative median imputation.

    4. Canonical string fields:
           never automatically impute.

    No missing value is fabricated for a protected field.
    """

    missing_handled: dict[str, int] = {}
    filled_columns: set[str] = set()

    for column_name in dataframe.columns:

        column = dataframe[column_name]

        missing_count = int(
            column.isna().sum()
        )

        if missing_count == 0:
            continue

        # ====================================================================
        # UNKNOWN RESEARCH VARIABLES
        # ====================================================================

        if (
            column_name
            not in constants.CANONICAL_FIELD_DEFINITIONS
        ):
            continue

        # ====================================================================
        # CENTRALIZED NON-IMPUTABLE POLICY
        # ====================================================================

        if (
            column_name
            in _NON_IMPUTABLE_CANONICAL_COLUMNS
        ):
            continue

        # ====================================================================
        # STRING FIELDS
        #
        # Never automatically impute descriptive/categorical information.
        # ====================================================================

        if (
            column_name
            in _STRING_CANONICAL_COLUMNS
        ):

            if (
                column_name
                not in _STRING_IMPUTATION_COLUMNS
            ):
                continue

        # ====================================================================
        # NUMERIC CONSERVATIVE MEDIAN IMPUTATION
        # ====================================================================

        if (
            column_name
            in _NUMERIC_IMPUTATION_COLUMNS
        ):

            if not pd.api.types.is_numeric_dtype(
                column
            ):
                continue

            median = column.median()

            if pd.isna(median):
                continue

            dataframe[column_name] = (
                column.fillna(
                    median
                )
            )

            missing_handled[
                column_name
            ] = missing_count

            filled_columns.add(
                column_name
            )

            continue

        # ====================================================================
        # ALL OTHER FIELDS
        # ====================================================================

        continue

    return (
        dataframe,
        missing_handled,
        filled_columns,
    )


# ============================================================================
# PREPROCESSING METADATA
# ============================================================================


def _build_processed_column_result(
    dataframe: pd.DataFrame,
    column_name: str,
    original_data_types: dict[str, str],
    original_missing_values: dict[str, int],
    trimmed_columns: set[str],
    converted_columns: set[str],
    filled_columns: set[str],
    missing_handled: dict[str, int],
    renamed_columns: set[str],
) -> ColumnPreprocessingResult:
    """
    Build deterministic preprocessing metadata for one final column.
    """

    applied_transformations: list[str] = []

    if column_name in renamed_columns:

        applied_transformations.append(
            "standardized_column_name"
        )

    if column_name in trimmed_columns:

        applied_transformations.append(
            "trimmed_string_values"
        )

    if column_name in converted_columns:

        applied_transformations.append(
            "converted_datatype"
        )

    if column_name in filled_columns:

        applied_transformations.append(
            "filled_missing_values"
        )

    return ColumnPreprocessingResult(
        column_name=column_name,
        original_data_type=(
            original_data_types.get(
                column_name,
                "unknown",
            )
        ),
        final_data_type=str(
            dataframe[column_name].dtype
        ),
        original_missing_values=(
            original_missing_values.get(
                column_name,
                0,
            )
        ),
        missing_values_handled=(
            missing_handled.get(
                column_name,
                0,
            )
        ),
        remaining_missing_values=int(
            dataframe[column_name].isna().sum()
        ),
        applied_transformations=(
            applied_transformations
        ),
    )


# ============================================================================
# STEP METADATA
# ============================================================================


def _build_preprocessing_steps(
    *,
    renamed_columns: set[str],
    trimmed_columns: set[str],
    duplicate_rows_removed: int,
    empty_rows_removed: int,
    empty_columns_removed: list[str],
    converted_columns: set[str],
    filled_columns: set[str],
) -> list[str]:
    """
    Report only preprocessing operations that actually changed the dataset.

    This keeps the API metadata truthful rather than reporting every possible
    operation merely because the service has the capability to perform it.
    """

    steps: list[str] = []

    if renamed_columns:
        steps.append(
            "standardized_column_names"
        )

    if trimmed_columns:
        steps.append(
            "trimmed_string_values"
        )

    if duplicate_rows_removed > 0:
        steps.append(
            "removed_duplicate_rows"
        )

    if empty_rows_removed > 0:
        steps.append(
            "removed_empty_rows"
        )

    if empty_columns_removed:
        steps.append(
            "removed_empty_columns"
        )

    if converted_columns:
        steps.append(
            "converted_datatypes"
        )

    if filled_columns:
        steps.append(
            "handled_missing_values"
        )

    return steps


# ============================================================================
# PUBLIC PREPROCESSING SERVICE
# ============================================================================


def preprocess_dataset(
    dataframe: pd.DataFrame,
    validation_result: DatasetValidationResult,
    compatibility_result: CompatibilityResult,
) -> tuple[pd.DataFrame, PreprocessingResult]:
    """
    Preprocess a validated, module-compatible dataset.

    Processing order

        1. Verify module compatibility.
        2. Validate input type.
        3. Create a defensive DataFrame copy.
        4. Apply compatibility-approved column mappings.
        5. Validate final column-name uniqueness.
        6. Capture original dtype/missingness metadata.
        7. Trim string values.
        8. Remove exact duplicate rows.
        9. Remove completely empty rows.
       10. Remove completely empty columns.
       11. Safely/coercively convert supported canonical datatypes.
       12. Apply conservative missing-value handling.
       13. Build per-column metadata.
       14. Build truthful preprocessing-step metadata.
       15. Return processed DataFrame and result contract.

    Compatibility remains authoritative.

    This function never:

        - performs schema matching;
        - changes module availability;
        - calls AI;
        - calculates quality scores;
        - generates visualizations;
        - persists files.
    """

    # =========================================================================
    # 1. COMPATIBILITY GATE
    # =========================================================================

    if not compatibility_result.is_compatible:

        raise ValueError(
            "Cannot preprocess a dataset that does not support "
            "any AquaLink module."
        )

    # =========================================================================
    # 2. INPUT SANITY
    # =========================================================================

    if not isinstance(
        dataframe,
        pd.DataFrame,
    ):

        raise TypeError(
            "preprocess_dataset expected a pandas DataFrame."
        )

    # =========================================================================
    # 3. DEFENSIVE COPY
    # =========================================================================

    dataframe = dataframe.copy()

    rows_before = len(
        dataframe
    )

    columns_before = len(
        dataframe.columns
    )

    # =========================================================================
    # 4. APPLY VERIFIED COMPATIBILITY MAPPINGS
    # =========================================================================

    rename_map = _build_column_rename_map(
        compatibility_result.detected_columns
    )

    dataframe = dataframe.rename(
        columns=rename_map
    )

    # =========================================================================
    # 5. FINAL COLUMN SAFETY CHECK
    # =========================================================================

    _validate_unique_column_names(
        dataframe
    )

    renamed_columns = {
        new_name
        for old_name, new_name
        in rename_map.items()
        if old_name != new_name
    }

    # =========================================================================
    # 6. CAPTURE SOURCE METADATA
    #
    # This occurs after compatibility-approved renaming but before any
    # content-level transformation.
    # =========================================================================

    original_data_types = {
        column_name: str(
            dataframe[column_name].dtype
        )
        for column_name in dataframe.columns
    }

    original_missing_values = {
        column_name: int(
            dataframe[column_name].isna().sum()
        )
        for column_name in dataframe.columns
    }

    # =========================================================================
    # 7. STRING CLEANING
    # =========================================================================

    (
        dataframe,
        trimmed_columns,
    ) = _trim_string_values(
        dataframe
    )

    # =========================================================================
    # 8. EXACT DUPLICATE ROW REMOVAL
    # =========================================================================

    (
        dataframe,
        duplicate_rows_removed,
    ) = _remove_duplicate_rows(
        dataframe
    )

    # =========================================================================
    # 9. COMPLETELY EMPTY ROW REMOVAL
    # =========================================================================

    (
        dataframe,
        empty_rows_removed,
    ) = _remove_empty_rows(
        dataframe
    )

    # =========================================================================
    # 10. COMPLETELY EMPTY COLUMN REMOVAL
    # =========================================================================

    (
        dataframe,
        empty_columns_removed,
    ) = _remove_empty_columns(
        dataframe
    )

    # =========================================================================
    # 11. ROBUST DATATYPE CONVERSION
    # =========================================================================

    (
        dataframe,
        converted_columns,
    ) = _convert_safe_datatypes(
        dataframe
    )

    # =========================================================================
    # 12. CONSERVATIVE MISSINGNESS HANDLING
    # =========================================================================

    (
        dataframe,
        missing_handled,
        filled_columns,
    ) = _fill_missing_values(
        dataframe
    )

    # =========================================================================
    # 13. BUILD PER-COLUMN METADATA
    # =========================================================================

    columns_processed: list[
        ColumnPreprocessingResult
    ] = []

    for column_name in dataframe.columns:

        columns_processed.append(
            _build_processed_column_result(
                dataframe=dataframe,
                column_name=column_name,
                original_data_types=(
                    original_data_types
                ),
                original_missing_values=(
                    original_missing_values
                ),
                trimmed_columns=(
                    trimmed_columns
                ),
                converted_columns=(
                    converted_columns
                ),
                filled_columns=(
                    filled_columns
                ),
                missing_handled=(
                    missing_handled
                ),
                renamed_columns=(
                    renamed_columns
                ),
            )
        )

    # =========================================================================
    # 14. COUNT MODIFIED COLUMNS
    # =========================================================================

    columns_modified = sum(
        1
        for column_result
        in columns_processed
        if column_result.applied_transformations
    )

    # =========================================================================
    # 15. TRUTHFUL STEP METADATA
    # =========================================================================

    preprocessing_steps = (
        _build_preprocessing_steps(
            renamed_columns=(
                renamed_columns
            ),
            trimmed_columns=(
                trimmed_columns
            ),
            duplicate_rows_removed=(
                duplicate_rows_removed
            ),
            empty_rows_removed=(
                empty_rows_removed
            ),
            empty_columns_removed=(
                empty_columns_removed
            ),
            converted_columns=(
                converted_columns
            ),
            filled_columns=(
                filled_columns
            ),
        )
    )

    # =========================================================================
    # 16. FINAL PREPROCESSING CONTRACT
    # =========================================================================

    preprocessing_result = PreprocessingResult(
        filename=validation_result.filename,
        preprocessing_completed=True,
        rows_before=rows_before,
        rows_after=len(
            dataframe
        ),
        columns_before=columns_before,
        columns_after=len(
            dataframe.columns
        ),
        duplicate_rows_removed=(
            duplicate_rows_removed
        ),
        empty_rows_removed=(
            empty_rows_removed
        ),
        empty_columns_removed=len(
            empty_columns_removed
        ),
        columns_modified=(
            columns_modified
        ),
        columns_processed=(
            columns_processed
        ),
        preprocessing_steps=(
            preprocessing_steps
        ),
    )

    # =========================================================================
    # 17. RETURN
    # =========================================================================

    return (
        dataframe,
        preprocessing_result,
    )