"""
Compatibility service for the AquaLink data-ingestion pipeline.

This service is the authoritative deterministic schema-matching layer.

Pipeline position:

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
----------------
1. Normalize incoming column headers.
2. Detect canonical AquaLink fields using centralized aliases.
3. Handle realistic header variations and conservative typos.
4. Prevent semantic false-positive matches.
5. Detect ambiguous field mappings.
6. Prevent duplicate canonical assignments.
7. Evaluate AquaLink modules independently.
8. Calculate module-coverage compatibility.
9. Produce a researcher-facing compatibility recommendation.
10. Provide a shared compatibility-result builder for deterministic
    and verified AI-assisted mappings.

This service does NOT
---------------------
- read uploaded files;
- clean dataset values;
- impute missing values;
- validate numeric ranges;
- parse datetime values;
- calculate dataset quality;
- perform statistical analysis;
- call AI services;
- use embeddings.

Architecture rule
-----------------
A dataset does NOT need every canonical AquaLink field.

Module compatibility is evaluated independently from:

    constants.MODULE_REQUIRED_ALL
    constants.MODULE_REQUIRED_ANY

Therefore:

    latitude + longitude
        -> Spatial Mapping

    species_name
        -> Species Identification

    depth_meters OR
    water_temperature_celsius OR
    salinity_ppt
        -> Oceanographic

A dataset is considered globally compatible for preprocessing when it
supports at least one AquaLink module.

All schema definitions, aliases, module requirements, normalization
vocabulary, and semantic-safety vocabulary are centralized in:

    app.core.constants

Runtime configuration belongs in:

    app.core.config
"""

from __future__ import annotations

import difflib
from typing import Final

from app.core import constants
from app.schemas.compatibility import (
    CompatibilityResult,
    DetectedColumn,
)
from app.schemas.validation import DatasetValidationResult


# ============================================================================
# MATCHING CONFIGURATION
# ============================================================================

# Exact normalized-token matches receive full confidence.
EXACT_MATCH_CONFIDENCE: Final[float] = 1.0

# Fuzzy matches must remain below exact confidence.
FUZZY_MATCH_CONFIDENCE_CAP: Final[float] = 0.95

# Minimum Dice similarity required before a fuzzy candidate is considered.
WEAK_MATCH_THRESHOLD: Final[float] = 0.55

# Best candidate must beat the second-best candidate by at least this amount.
# Otherwise the field mapping is considered ambiguous.
AMBIGUITY_MARGIN: Final[float] = 0.08

# Conservative single-token typo correction.
TYPO_MATCH_RATIO: Final[float] = 0.84
TYPO_MIN_TOKEN_LENGTH: Final[int] = 4

# Confidence comparison tolerance used when resolving duplicate canonical
# assignments.
CONFIDENCE_EPSILON: Final[float] = 1e-9

# Single-character source headers such as "x" and "y" are too ambiguous for
# fuzzy semantic matching. Trusted exact aliases remain valid.
FUZZY_SINGLE_TOKEN_BLOCKLIST: Final[frozenset[str]] = frozenset(
    {
        "x",
        "y",
    }
)

# Context words that make "long" meaningfully different from longitude.
#
# Example:
#
#     Long Reference
#
# must NOT become:
#
#     longitude
#
# Legitimate "Long"/"Long_deg"/"Longitude" headers remain supported.
LONGITUDE_CONTEXT_EXCLUSION_WORDS: Final[frozenset[str]] = frozenset(
    {
        "reference",
        "description",
        "desc",
        "value",
        "range",
        "class",
        "method",
        "protocol",
        "procedure",
        "organization",
        "doi",
        "url",
        "link",
        "name",
        "label",
    }
)


# ============================================================================
# STEP 1 — HEADER NORMALIZATION
# ============================================================================


def _normalize_header(header: str) -> str:
    """
    Normalize a raw dataset column header.

    Processing:

        1. Convert defensively to string.
        2. Strip surrounding whitespace.
        3. Lowercase.
        4. Replace configured separators with spaces.
        5. Collapse repeated whitespace.

    Example:

        "GPS_Latitude_WGS84"
            -> "gps latitude wgs84"
    """

    normalized = str(header).strip().lower()

    for separator in constants.COMMON_SEPARATOR_CHARACTERS:
        normalized = normalized.replace(
            separator,
            " ",
        )

    return " ".join(
        normalized.split()
    )


# ============================================================================
# STEP 2 — TOKENIZATION
# ============================================================================


def _tokenize_header(
    normalized_header: str,
) -> list[str]:
    """
    Split a normalized header into lowercase tokens.
    """

    return normalized_header.split()


# ============================================================================
# STEPS 3–4 — STOP WORD REMOVAL + SEMANTIC NORMALIZATION
# ============================================================================


def _normalize_tokens(
    tokens: list[str],
) -> list[str]:
    """
    Remove low-information stop words and apply AquaLink's shared
    semantic normalization vocabulary.

    Compatibility logic remains deterministic; this function only applies
    vocabulary defined in constants.py.
    """

    meaningful_tokens = [
        token
        for token in tokens
        if token not in constants.COMMON_STOP_WORDS
    ]

    return [
        constants.COMMON_WORD_NORMALIZATION.get(
            token,
            token,
        )
        for token in meaningful_tokens
    ]


def _extract_normalized_tokens(
    raw_text: str,
) -> frozenset[str]:
    """
    Normalize a canonical field or trusted alias into a token signature.

    Typo correction is intentionally NOT performed here.
    """

    normalized_header = _normalize_header(
        raw_text
    )

    tokens = _tokenize_header(
        normalized_header
    )

    return frozenset(
        _normalize_tokens(
            tokens
        )
    )


# ============================================================================
# STEP 5 — BUILD CANONICAL ALIAS LOOKUPS
# ============================================================================


def _build_normalized_alias_lookup() -> tuple[
    dict[frozenset[str], str],
    dict[str, list[frozenset[str]]],
]:
    """
    Build deterministic lookup structures from centralized aliases.

    Returns
    -------
    exact_lookup:
        Unique normalized token signature -> canonical field.

    alias_token_sets_by_field:
        Canonical field -> every normalized alias signature.

    Safety rule
    ----------
    A normalized signature belonging to multiple canonical fields is
    deliberately excluded from exact_lookup.

    This prevents arbitrary deterministic selection when aliases collide.
    """

    alias_token_sets_by_field: dict[
        str,
        list[frozenset[str]],
    ] = {}

    signature_owners: dict[
        frozenset[str],
        set[str],
    ] = {}

    for canonical_name, aliases in constants.COLUMN_ALIASES.items():

        token_sets: list[
            frozenset[str]
        ] = []

        candidate_names = (
            canonical_name,
            *aliases,
        )

        for raw_name in candidate_names:

            token_set = _extract_normalized_tokens(
                raw_name
            )

            if not token_set:
                continue

            if token_set not in token_sets:
                token_sets.append(
                    token_set
                )

            signature_owners.setdefault(
                token_set,
                set(),
            ).add(
                canonical_name
            )

        alias_token_sets_by_field[
            canonical_name
        ] = token_sets

    exact_lookup = {
        signature: next(iter(owners))
        for signature, owners in signature_owners.items()
        if len(owners) == 1
    }

    return (
        exact_lookup,
        alias_token_sets_by_field,
    )


# ============================================================================
# STEP 6 — BUILD TYPO CORRECTION VOCABULARY
# ============================================================================


def _build_typo_correction_vocabulary() -> tuple[
    frozenset[str],
    tuple[str, ...],
]:
    """
    Build the trusted vocabulary used for conservative typo correction.

    Only vocabulary already present in AquaLink's canonical schema and
    normalization system may become a typo target.
    """

    vocabulary: set[str] = set()

    vocabulary.update(
        constants.COMMON_WORD_NORMALIZATION.keys()
    )

    vocabulary.update(
        constants.COMMON_WORD_NORMALIZATION.values()
    )

    for canonical_name, aliases in constants.COLUMN_ALIASES.items():

        for raw_name in (
            canonical_name,
            *aliases,
        ):

            normalized = _normalize_header(
                raw_name
            )

            for token in _tokenize_header(
                normalized
            ):

                if (
                    token
                    not in constants.COMMON_STOP_WORDS
                ):
                    vocabulary.add(
                        token
                    )

    sorted_vocabulary = tuple(
        sorted(vocabulary)
    )

    return (
        frozenset(vocabulary),
        sorted_vocabulary,
    )


# ============================================================================
# STEP 7 — CONSERVATIVE TYPO CORRECTION
# ============================================================================


def _correct_typos(
    tokens: list[str],
    vocabulary: frozenset[str],
    sorted_vocabulary: tuple[str, ...],
) -> list[str]:
    """
    Correct realistic single-token spelling mistakes.

    A correction is attempted only when:

        - the token is unknown;
        - the token is sufficiently long;
        - the token is sufficiently similar to trusted vocabulary.

    Unknown tokens remain unchanged.
    """

    corrected_tokens: list[str] = []

    for token in tokens:

        if (
            token in vocabulary
            or len(token) < TYPO_MIN_TOKEN_LENGTH
        ):
            corrected_tokens.append(
                token
            )
            continue

        close_matches = difflib.get_close_matches(
            token,
            sorted_vocabulary,
            n=1,
            cutoff=TYPO_MATCH_RATIO,
        )

        if close_matches:
            corrected_tokens.append(
                close_matches[0]
            )
        else:
            corrected_tokens.append(
                token
            )

    return corrected_tokens


# ============================================================================
# STEP 8 — SEMANTIC FALSE-POSITIVE PROTECTION
# ============================================================================


def _has_disqualifying_modifier(
    raw_tokens: list[str],
) -> bool:
    """
    Return True when a header contains a semantic modifier that changes
    the meaning of a candidate field.

    Examples:

        species count
        species id
        temperature method
        location type

    These must NOT silently become:

        species_name
        water_temperature_celsius
        location_name

    The authoritative modifier vocabulary comes from constants.py.
    """

    disqualifying_words = {
        str(word).strip().lower()
        for word in constants.DISQUALIFYING_MODIFIER_WORDS
    }

    return any(
        token.strip().lower()
        in disqualifying_words
        for token in raw_tokens
    )


def _has_contextual_false_positive(
    raw_tokens: list[str],
) -> bool:
    """
    Detect contextual header patterns that are unsafe for fuzzy matching.

    This protects against cases where one generic token has a plausible
    canonical meaning but the complete header clearly describes something
    else.

    Current protected case:

        long reference
            ↓
        must NOT become longitude

    Important:

        "longitude"
        "longitude_deg"
        "long"
        "long_deg"

    remain valid because the protection targets contextual use of the
    generic token "long", not the canonical longitude vocabulary itself.
    """

    normalized_tokens = {
        token.strip().lower()
        for token in raw_tokens
    }

    if (
        "long" in normalized_tokens
        and (
            normalized_tokens
            & LONGITUDE_CONTEXT_EXCLUSION_WORDS
        )
    ):
        return True

    return False


def _is_fuzzy_matching_blocked(
    raw_tokens: list[str],
) -> bool:
    """
    Determine whether fuzzy matching should be skipped for the raw header.

    Single-character coordinate headers such as "x" and "y" are deliberately
    not allowed to become fuzzy longitude/latitude matches.

    Trusted exact aliases are still handled before this check.
    """

    normalized_tokens = {
        token.strip().lower()
        for token in raw_tokens
    }

    if not normalized_tokens:
        return True

    if (
        len(normalized_tokens) == 1
        and (
            normalized_tokens
            & FUZZY_SINGLE_TOKEN_BLOCKLIST
        )
    ):
        return True

    return False


# ============================================================================
# STEP 9 — FUZZY FIELD SCORING
# ============================================================================


def _score_field_candidates(
    column_tokens: frozenset[str],
    alias_token_sets_by_field: dict[
        str,
        list[frozenset[str]],
    ],
) -> dict[str, float]:
    """
    Calculate Dice similarity between one incoming column and every
    canonical field.

    Formula:

        Dice(A, B)
            = 2 * |A ∩ B|
              --------------
                |A| + |B|

    For each canonical field only its strongest alias score is retained.
    """

    field_scores: dict[str, float] = {}

    if not column_tokens:
        return field_scores

    for canonical_name, alias_token_sets in (
        alias_token_sets_by_field.items()
    ):

        best_score = 0.0

        for alias_tokens in alias_token_sets:

            if not alias_tokens:
                continue

            overlap = (
                column_tokens
                & alias_tokens
            )

            if not overlap:
                continue

            dice_score = (
                2.0 * len(overlap)
            ) / (
                len(column_tokens)
                + len(alias_tokens)
            )

            best_score = max(
                best_score,
                dice_score,
            )

        if best_score > 0.0:
            field_scores[
                canonical_name
            ] = best_score

    return field_scores


# ============================================================================
# STEP 10 — BEST MATCH + AMBIGUITY RESOLUTION
# ============================================================================


def _resolve_best_match(
    field_scores: dict[str, float],
) -> tuple[str | None, float]:
    """
    Resolve the strongest canonical candidate.

    Rules:

        1. No candidates -> unknown.
        2. Candidate below minimum threshold -> unknown.
        3. Best and second-best too close -> unknown.
        4. Otherwise accept best candidate.
        5. Fuzzy confidence remains below exact confidence.

    Stable alphabetical tie-breaking guarantees deterministic results.
    """

    if not field_scores:
        return (
            None,
            0.0,
        )

    ranked_fields = sorted(
        field_scores.items(),
        key=lambda item: (
            -item[1],
            item[0],
        ),
    )

    best_field, best_score = ranked_fields[0]

    if best_score < WEAK_MATCH_THRESHOLD:
        return (
            None,
            0.0,
        )

    if len(ranked_fields) > 1:

        _, second_best_score = ranked_fields[1]

        if (
            best_score
            - second_best_score
            < AMBIGUITY_MARGIN
        ):
            return (
                None,
                0.0,
            )

    return (
        best_field,
        min(
            best_score,
            FUZZY_MATCH_CONFIDENCE_CAP,
        ),
    )


# ============================================================================
# STEP 11 — DETECT DATASET COLUMNS
# ============================================================================


def _detect_columns(
    column_names: list[str],
    exact_lookup: dict[frozenset[str], str],
    alias_token_sets_by_field: dict[
        str,
        list[frozenset[str]],
    ],
    typo_vocabulary: frozenset[str],
    sorted_typo_vocabulary: tuple[str, ...],
) -> list[DetectedColumn]:
    """
    Detect the canonical semantic meaning of every incoming dataset column.

    Matching order:

        1. Normalize header.
        2. Tokenize.
        3. Reject empty / semantically unsafe headers.
        4. Try exact normalized match.
        5. Apply contextual fuzzy-safety checks.
        6. Apply conservative typo correction.
        7. Run fuzzy scoring.
        8. Resolve ambiguity.
        9. Return DetectedColumn.

    Every source column receives exactly one result.
    """

    detected_columns: list[
        DetectedColumn
    ] = []

    for raw_name in column_names:

        name = str(
            raw_name
        )

        normalized_header = _normalize_header(
            name
        )

        raw_tokens = _tokenize_header(
            normalized_header
        )

        # ---------------------------------------------------------------------
        # EMPTY / SEMANTICALLY UNSAFE HEADER
        # ---------------------------------------------------------------------

        if (
            not raw_tokens
            or _has_disqualifying_modifier(
                raw_tokens
            )
        ):

            detected_columns.append(
                DetectedColumn(
                    original_name=name,
                    detected_as="unknown",
                    confidence=0.0,
                )
            )

            continue

        # ---------------------------------------------------------------------
        # EXACT NORMALIZED MATCH
        #
        # Exact aliases always get first priority.
        #
        # Example:
        #
        #     Latitude
        #         -> latitude 1.00
        #
        #     Longitude
        #         -> longitude 1.00
        #
        # This is important because weaker fuzzy competitors such as x/y
        # must never override a trusted exact mapping.
        # ---------------------------------------------------------------------

        exact_token_set = frozenset(
            _normalize_tokens(
                raw_tokens
            )
        )

        canonical_name = exact_lookup.get(
            exact_token_set
        )

        if canonical_name:

            detected_columns.append(
                DetectedColumn(
                    original_name=name,
                    detected_as=canonical_name,
                    confidence=EXACT_MATCH_CONFIDENCE,
                )
            )

            continue

        # ---------------------------------------------------------------------
        # CONTEXTUAL FALSE-POSITIVE PROTECTION
        #
        # Example:
        #
        #     Long Reference
        #
        # contains "long" but is clearly not a longitude measurement.
        # ---------------------------------------------------------------------

        if _has_contextual_false_positive(
            raw_tokens
        ):

            detected_columns.append(
                DetectedColumn(
                    original_name=name,
                    detected_as="unknown",
                    confidence=0.0,
                )
            )

            continue

        # ---------------------------------------------------------------------
        # FUZZY SINGLE-TOKEN PROTECTION
        #
        # Example:
        #
        #     x
        #     y
        #
        # These are too ambiguous to infer as coordinates by fuzzy matching.
        #
        # Exact trusted aliases such as x_coord / y_coord were already handled
        # above.
        # ---------------------------------------------------------------------

        if _is_fuzzy_matching_blocked(
            raw_tokens
        ):

            detected_columns.append(
                DetectedColumn(
                    original_name=name,
                    detected_as="unknown",
                    confidence=0.0,
                )
            )

            continue

        # ---------------------------------------------------------------------
        # CONSERVATIVE TYPO CORRECTION
        # ---------------------------------------------------------------------

        corrected_tokens = _correct_typos(
            tokens=raw_tokens,
            vocabulary=typo_vocabulary,
            sorted_vocabulary=sorted_typo_vocabulary,
        )

        column_tokens = frozenset(
            _normalize_tokens(
                corrected_tokens
            )
        )

        # ---------------------------------------------------------------------
        # FUZZY SCORING
        # ---------------------------------------------------------------------

        field_scores = _score_field_candidates(
            column_tokens=column_tokens,
            alias_token_sets_by_field=(
                alias_token_sets_by_field
            ),
        )

        (
            canonical_name,
            confidence,
        ) = _resolve_best_match(
            field_scores
        )

        detected_columns.append(
            DetectedColumn(
                original_name=name,
                detected_as=(
                    canonical_name
                    or "unknown"
                ),
                confidence=confidence,
            )
        )

    return detected_columns


# ============================================================================
# STEP 12 — CONFIDENCE-AWARE DUPLICATE CANONICAL MAPPING PROTECTION
# ============================================================================


def _resolve_duplicate_canonical_mappings(
    detected_columns: list[DetectedColumn],
) -> list[DetectedColumn]:
    """
    Resolve multiple source columns mapping to the same canonical field.

    Previous behavior
    -----------------
    The old implementation downgraded ALL competing mappings to unknown.

    That is too destructive.

    Example:

        Latitude       -> latitude   1.00
        y              -> latitude   0.67

    The correct behavior is:

        Latitude       -> latitude   1.00
        y              -> unknown    0.00

    Likewise:

        Longitude      -> longitude  1.00
        Long Reference -> longitude  0.67
        x              -> longitude  0.67

    becomes:

        Longitude      -> longitude  1.00
        Long Reference -> unknown    0.00
        x              -> unknown    0.00

    Resolution policy
    -----------------
    1. Canonical fields with only one source mapping remain unchanged.
    2. If multiple sources map to one canonical field:
         a. retain the strongest-confidence source mapping;
         b. downgrade weaker mappings to unknown.
    3. If the strongest confidence is genuinely tied:
         a. downgrade all tied competitors to unknown.
    4. Exact matches therefore outrank fuzzy matches deterministically.
    5. No source column is silently renamed or merged.
    """

    canonical_to_indices: dict[
        str,
        list[int],
    ] = {}

    for index, column in enumerate(
        detected_columns
    ):

        if column.detected_as == "unknown":
            continue

        canonical_to_indices.setdefault(
            column.detected_as,
            [],
        ).append(index)

    resolved_columns = list(
        detected_columns
    )

    for canonical_name, indices in (
        canonical_to_indices.items()
    ):

        if len(indices) <= 1:
            continue

        # Rank all competing source columns by confidence, then original
        # position to guarantee deterministic behavior.
        ranked_indices = sorted(
            indices,
            key=lambda index: (
                -float(
                    detected_columns[
                        index
                    ].confidence
                ),
                index,
            ),
        )

        best_index = ranked_indices[0]

        best_confidence = float(
            detected_columns[
                best_index
            ].confidence
        )

        tied_best_indices = [
            index
            for index in ranked_indices
            if abs(
                float(
                    detected_columns[
                        index
                    ].confidence
                )
                - best_confidence
            )
            <= CONFIDENCE_EPSILON
        ]

        # Genuine tie at the highest confidence:
        #
        # We do not guess.
        #
        # AI #1 / researcher review may later resolve it.
        if len(tied_best_indices) > 1:

            for index in indices:

                resolved_columns[
                    index
                ] = DetectedColumn(
                    original_name=(
                        detected_columns[
                            index
                        ].original_name
                    ),
                    detected_as="unknown",
                    confidence=0.0,
                )

            continue

        # Strongest match wins.
        #
        # All weaker competitors become unknown.
        for index in indices:

            if index == best_index:
                continue

            resolved_columns[
                index
            ] = DetectedColumn(
                original_name=(
                    detected_columns[
                        index
                    ].original_name
                ),
                detected_as="unknown",
                confidence=0.0,
            )

    return resolved_columns


# ============================================================================
# STEP 13 — MODULE COMPATIBILITY EVALUATION
# ============================================================================


def _evaluate_module_compatibility(
    detected_columns: list[DetectedColumn],
) -> tuple[
    list[str],
    list[str],
    dict[str, list[str]],
]:
    """
    Evaluate each AquaLink module independently.

    Authoritative sources:

        constants.MODULE_REQUIRED_ALL
        constants.MODULE_REQUIRED_ANY

    A module is available when:

        ALL requirements are satisfied
        AND
        at least one ANY requirement is satisfied
        (when ANY requirements exist)

    Returns
    -------
    available_modules
        Modules whose requirements are satisfied.

    missing_modules
        Modules whose requirements are not satisfied.

    missing_requirements_by_module
        Requirements still missing for each unavailable module.
    """

    matched_fields = {
        column.detected_as
        for column in detected_columns
        if column.detected_as != "unknown"
    }

    available_modules: list[str] = []
    missing_modules: list[str] = []

    missing_requirements_by_module: dict[
        str,
        list[str],
    ] = {}

    for module in constants.ALL_AQUALINK_MODULES:

        required_all = set(
            constants.MODULE_REQUIRED_ALL.get(
                module,
                (),
            )
        )

        required_any = set(
            constants.MODULE_REQUIRED_ANY.get(
                module,
                (),
            )
        )

        missing_all = (
            required_all
            - matched_fields
        )

        any_satisfied = (
            not required_any
            or bool(
                required_any
                & matched_fields
            )
        )

        if (
            not missing_all
            and any_satisfied
        ):

            available_modules.append(
                module
            )

            continue

        missing_modules.append(
            module
        )

        missing_requirements: set[str] = set(
            missing_all
        )

        if (
            required_any
            and not any_satisfied
        ):

            missing_requirements.update(
                required_any
            )

        missing_requirements_by_module[
            module
        ] = sorted(
            missing_requirements
        )

    return (
        available_modules,
        missing_modules,
        missing_requirements_by_module,
    )


# ============================================================================
# STEP 14 — RESPONSE FIELD CATEGORIZATION
# ============================================================================


def _categorize_columns(
    detected_columns: list[DetectedColumn],
    available_modules: list[str],
    missing_requirements_by_module: dict[
        str,
        list[str],
    ],
) -> tuple[
    list[str],
    list[str],
    list[str],
    list[str],
]:
    """
    Build the compatibility response's legacy field categories.

    IMPORTANT
    ---------
    `required_columns_found` and `required_columns_missing` are maintained
    for API/backward compatibility.

    They are NOT used to decide whether the dataset can proceed.

    The true compatibility authority is:

        available_modules

    Categories
    ----------
    required_columns_found:
        Canonical fields that directly establish at least one currently
        available module.

    required_columns_missing:
        Canonical fields required by currently unavailable modules.

    optional_columns_found:
        Recognized canonical fields not required to establish currently
        available modules.

    unknown_columns:
        Original source headers that remain unresolved.
    """

    matched_canonical_names = {
        column.detected_as
        for column in detected_columns
        if column.detected_as != "unknown"
    }

    # -------------------------------------------------------------------------
    # REQUIRED FIELDS FOUND
    # -------------------------------------------------------------------------

    required_columns_found_set: set[str] = set()

    for module in available_modules:

        required_all = constants.MODULE_REQUIRED_ALL.get(
            module,
            (),
        )

        required_any = constants.MODULE_REQUIRED_ANY.get(
            module,
            (),
        )

        required_columns_found_set.update(
            field
            for field in required_all
            if field in matched_canonical_names
        )

        required_columns_found_set.update(
            field
            for field in required_any
            if field in matched_canonical_names
        )

    # -------------------------------------------------------------------------
    # REQUIRED FIELDS MISSING
    # -------------------------------------------------------------------------

    required_columns_missing_set: set[str] = set()

    for module, missing_fields in (
        missing_requirements_by_module.items()
    ):

        if module in available_modules:
            continue

        required_columns_missing_set.update(
            missing_fields
        )

    # A field cannot simultaneously be reported as found and missing.
    required_columns_missing_set.difference_update(
        required_columns_found_set
    )

    # -------------------------------------------------------------------------
    # OPTIONAL FIELDS FOUND
    # -------------------------------------------------------------------------

    optional_columns_found = [
        field
        for field in constants.OPTIONAL_COLUMNS
        if (
            field in matched_canonical_names
            and field not in required_columns_found_set
        )
    ]

    optional_columns_found = list(
        dict.fromkeys(
            optional_columns_found
        )
    )

    # -------------------------------------------------------------------------
    # UNKNOWN SOURCE COLUMNS
    # -------------------------------------------------------------------------

    unknown_columns = [
        column.original_name
        for column in detected_columns
        if column.detected_as == "unknown"
    ]

    return (
        sorted(
            required_columns_found_set
        ),
        sorted(
            required_columns_missing_set
        ),
        optional_columns_found,
        unknown_columns,
    )


# ============================================================================
# STEP 15 — MODULE COVERAGE SCORE
# ============================================================================


def _calculate_compatibility_score(
    available_modules: list[str],
) -> float:
    """
    Calculate compatibility as AquaLink module coverage.

    Formula:

        available modules
        -----------------
        total modules

    With the current three modules:

        3/3 -> 1.00
        2/3 -> 0.67
        1/3 -> 0.33
        0/3 -> 0.00

    This score deliberately measures module coverage, not the percentage of
    canonical columns detected.
    """

    total_modules = len(
        constants.ALL_AQUALINK_MODULES
    )

    if total_modules == 0:
        return 0.0

    return (
        len(
            available_modules
        )
        / total_modules
    )


# ============================================================================
# STEP 16 — RESEARCHER-FACING RECOMMENDATION
# ============================================================================


def _build_recommendation(
    available_modules: list[str],
    missing_modules: list[str],
) -> str:
    """
    Build a concise researcher-facing compatibility recommendation.

    A dataset is considered compatible when at least one AquaLink module
    is available.
    """

    if not available_modules:

        return (
            "Dataset does not contain sufficient recognized schema "
            "information to support any AquaLink module."
        )

    available_names = [
        constants.MODULE_DISPLAY_NAMES.get(
            module,
            module,
        )
        for module in available_modules
    ]

    available_text = ", ".join(
        available_names
    )

    if not missing_modules:

        return (
            "Dataset supports all AquaLink modules: "
            f"{available_text}."
        )

    missing_names = [
        constants.MODULE_DISPLAY_NAMES.get(
            module,
            module,
        )
        for module in missing_modules
    ]

    missing_text = ", ".join(
        missing_names
    )

    return (
        f"Dataset supports: {available_text}. "
        f"Unavailable modules: {missing_text}."
    )


# ============================================================================
# STEP 17 — SHARED COMPATIBILITY RESULT BUILDER
# ============================================================================


def build_compatibility_result(
    filename: str,
    detected_columns: list[DetectedColumn],
) -> CompatibilityResult:
    """
    Build the final module-aware CompatibilityResult.

    This function is intentionally shared by:

        1. deterministic compatibility evaluation;
        2. verified AI-assisted schema mapping.

    Therefore AI never owns:

        - canonical truth;
        - module availability;
        - compatibility scoring.

    Every accepted AI mapping is re-evaluated through this same deterministic
    path before preprocessing.
    """

    # -------------------------------------------------------------------------
    # 1. Confidence-aware duplicate canonical resolution.
    # -------------------------------------------------------------------------

    resolved_detected_columns = (
        _resolve_duplicate_canonical_mappings(
            detected_columns
        )
    )

    # -------------------------------------------------------------------------
    # 2. Evaluate each module independently.
    # -------------------------------------------------------------------------

    (
        available_modules,
        missing_modules,
        missing_requirements_by_module,
    ) = _evaluate_module_compatibility(
        resolved_detected_columns
    )

    # -------------------------------------------------------------------------
    # 3. Build backward-compatible field categories.
    # -------------------------------------------------------------------------

    (
        required_columns_found,
        required_columns_missing,
        optional_columns_found,
        unknown_columns,
    ) = _categorize_columns(
        detected_columns=resolved_detected_columns,
        available_modules=available_modules,
        missing_requirements_by_module=(
            missing_requirements_by_module
        ),
    )

    # -------------------------------------------------------------------------
    # 4. Overall compatibility.
    #
    # IMPORTANT:
    # A dataset only needs ONE supported AquaLink module to continue.
    # -------------------------------------------------------------------------

    is_compatible = bool(
        available_modules
    )

    # -------------------------------------------------------------------------
    # 5. Module coverage score.
    # -------------------------------------------------------------------------

    compatibility_score = (
        _calculate_compatibility_score(
            available_modules
        )
    )

    # -------------------------------------------------------------------------
    # 6. Researcher-facing recommendation.
    # -------------------------------------------------------------------------

    recommendation = _build_recommendation(
        available_modules=available_modules,
        missing_modules=missing_modules,
    )

    # -------------------------------------------------------------------------
    # 7. Final structured contract.
    # -------------------------------------------------------------------------

    return CompatibilityResult(
        filename=filename,
        is_compatible=is_compatible,
        compatibility_score=compatibility_score,
        detected_columns=resolved_detected_columns,
        required_columns_found=required_columns_found,
        required_columns_missing=required_columns_missing,
        optional_columns_found=optional_columns_found,
        unknown_columns=unknown_columns,
        available_modules=available_modules,
        missing_modules=missing_modules,
        recommendation=recommendation,
    )


# ============================================================================
# PUBLIC SERVICE ENTRY POINT
# ============================================================================


def evaluate_compatibility(
    validation_result: DatasetValidationResult,
) -> CompatibilityResult:
    """
    Evaluate a validated dataset against all AquaLink module profiles.

    Workflow:

        DatasetValidationResult
                 ↓
        Extract source column names
                 ↓
        Build normalized alias lookup
                 ↓
        Build trusted typo vocabulary
                 ↓
        Detect canonical fields
                 ↓
        Confidence-aware duplicate resolution
                 ↓
        Evaluate module requirements independently
                 ↓
        Calculate module coverage
                 ↓
        Build CompatibilityResult

    Legacy global required-column definitions are intentionally NOT used to
    decide overall compatibility.
    """

    # -------------------------------------------------------------------------
    # 1. Extract validated source column names.
    # -------------------------------------------------------------------------

    column_names = [
        column.column_name
        for column in validation_result.columns
    ]

    # -------------------------------------------------------------------------
    # 2. Build deterministic matching structures.
    # -------------------------------------------------------------------------

    (
        exact_lookup,
        alias_token_sets_by_field,
    ) = _build_normalized_alias_lookup()

    (
        typo_vocabulary,
        sorted_typo_vocabulary,
    ) = _build_typo_correction_vocabulary()

    # -------------------------------------------------------------------------
    # 3. Detect canonical fields.
    # -------------------------------------------------------------------------

    detected_columns = _detect_columns(
        column_names=column_names,
        exact_lookup=exact_lookup,
        alias_token_sets_by_field=(
            alias_token_sets_by_field
        ),
        typo_vocabulary=typo_vocabulary,
        sorted_typo_vocabulary=sorted_typo_vocabulary,
    )

    # -------------------------------------------------------------------------
    # 4. Build the authoritative module-aware result.
    #
    # No preprocessing or AI happens here.
    # -------------------------------------------------------------------------

    return build_compatibility_result(
        filename=validation_result.filename,
        detected_columns=detected_columns,
    )