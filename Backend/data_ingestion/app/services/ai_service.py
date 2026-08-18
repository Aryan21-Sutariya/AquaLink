"""
AquaLink AI #1 — Schema Assistance Service.

This service provides bounded, advisory schema-mapping suggestions for
dataset columns that remain unresolved after deterministic compatibility
matching.

Pipeline position
-----------------

    validation_service
          ↓
    compatibility_service
          ↓
    AI #1 — schema assistance
          ↓
    Python verification gate
          ↓
    compatibility_service.build_compatibility_result()
          ↓
    preprocessing_service
          ↓
    summary_service
          ↓
    visualization_service
          ↓
    AI #2 — researcher recommendations

Architecture guarantees
------------------------

1. AI is advisory only.
2. Deterministic compatibility remains authoritative.
3. At most ONE Gemini request is attempted per invocation.
4. Gemini may only suggest canonical fields from constants.py.
5. Deterministic mappings cannot be overwritten.
6. One canonical field cannot be assigned to multiple source columns.
7. Semantic safety remains deterministic.
8. Confidence is independently validated by Python.
9. Omitted/uncertain mappings become deterministic "unknown".
10. Gemini failures never fail dataset ingestion.
11. Exact source-column names are preserved.
12. The Gemini client is explicitly closed after each request.
13. AI output is never applied directly to a DataFrame.
14. Final compatibility is always rebuilt through the deterministic
    compatibility service after verified AI suggestions.

Important design principle
--------------------------

Gemini is NOT required to resolve every unknown column.

For messy research datasets, the safest result is often:

    deterministic mapping
        +
    a few high-confidence AI mappings
        +
    everything else preserved as unknown

This prevents hallucinated schema assignments.

The final compatibility decision belongs exclusively to:

    app.services.compatibility_service
"""

from __future__ import annotations

import json
import logging
import math
from typing import Any

from app.core import constants
from app.core.config import settings
from app.schemas.ai import (
    AISchemaSuggestions,
    ColumnSuggestion,
    GeminiSchemaMappingResponse,
)

logger = logging.getLogger(__name__)


# ============================================================================
# AI EXECUTION LIMITS
# ============================================================================

# Maximum unresolved source columns that may be included in the AI prompt.
_MAX_UNKNOWN_COLUMNS_FOR_AI = 20

# Maximum sample values sent for one column.
_MAX_SAMPLE_VALUES_PER_COLUMN = 3

# Maximum length of one sample value.
_MAX_SAMPLE_STRING_LENGTH = 50

# Maximum length of a displayed source-column name in the prompt.
_MAX_COLUMN_NAME_LENGTH = 100

# AI must be more conservative than the deterministic matcher.
_MIN_AI_ACCEPTANCE_CONFIDENCE = 0.75

# Reasoning is informational only and therefore intentionally bounded.
_MAX_REASONING_LENGTH = 180

# Maximum number of mappings Gemini can return.
_MAX_AI_RESPONSE_MAPPINGS = 12

# Bounded output budget to avoid long/truncated model responses.
_GEMINI_MAX_OUTPUT_TOKENS = 1536


# ============================================================================
# GEMINI TRANSPORT SCHEMA
# ============================================================================

# This schema is intentionally smaller than the full Pydantic model.
#
# Gemini only needs to produce enough information for Python to perform
# deterministic verification afterward.
#
# Business validation is NOT delegated to this JSON schema.

_GEMINI_SCHEMA_MAPPING_TRANSPORT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "mappings": {
            "type": "array",
            "maxItems": _MAX_AI_RESPONSE_MAPPINGS,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "original_name": {
                        "type": "string",
                    },
                    "suggested_canonical_name": {
                        "type": "string",
                    },
                    "confidence": {
                        "type": "number",
                    },
                    "reasoning": {
                        "type": "string",
                    },
                },
                "required": [
                    "original_name",
                    "suggested_canonical_name",
                    "confidence",
                ],
            },
        },
    },
    "required": [
        "mappings",
    ],
}


# ============================================================================
# TEXT HELPERS
# ============================================================================


def _normalize_text(value: Any) -> str:
    """
    Normalize text for deterministic comparisons.

    Original source-column spelling is NOT changed by this function.
    """

    return " ".join(
        str(value).strip().lower().split()
    )


def _normalize_source_key(value: Any) -> str:
    """
    Build a stable case-insensitive lookup key for source-column names.

    Surrounding whitespace is ignored for comparison only.

    The original source name remains untouched elsewhere.
    """

    return _normalize_text(value)


def _truncate_text(
    value: Any,
    max_length: int,
) -> str:
    """
    Return a bounded string representation.
    """

    text = str(value).strip()

    if len(text) <= max_length:
        return text

    return (
        text[:max_length]
        + "..."
    )


def _safe_float(
    value: Any,
) -> float | None:
    """
    Convert a value to a finite float safely.

    Returns None for invalid, NaN, or infinite values.
    """

    try:
        numeric = float(value)

    except (
        TypeError,
        ValueError,
    ):
        return None

    if not math.isfinite(
        numeric
    ):
        return None

    return numeric


def _strip_json_code_fence(
    response_text: str,
) -> str:
    """
    Remove an optional Markdown JSON code fence.

    This is only a defensive fallback because structured JSON is requested
    from Gemini.
    """

    text = str(
        response_text
    ).strip()

    if text.startswith(
        "```json"
    ):

        text = text[
            len("```json"):
        ].strip()

        if text.endswith(
            "```"
        ):
            text = text[
                :-3
            ].strip()

        return text

    if text.startswith(
        "```"
    ):

        text = text[
            3:
        ].strip()

        if text.endswith(
            "```"
        ):
            text = text[
                :-3
            ].strip()

    return text


# ============================================================================
# SAMPLE-VALUE FORMATTING
# ============================================================================


def _format_sample_values(
    values: list[Any] | None,
) -> str:
    """
    Format a small bounded set of sample values.

    No semantic interpretation occurs here.
    """

    if not values:
        return "None"

    formatted: list[str] = []

    for value in values[
        :_MAX_SAMPLE_VALUES_PER_COLUMN
    ]:

        if value is None:
            continue

        if (
            isinstance(
                value,
                float,
            )
            and math.isnan(value)
        ):
            continue

        text = str(
            value
        ).strip()

        if not text:
            continue

        formatted.append(
            _truncate_text(
                text,
                _MAX_SAMPLE_STRING_LENGTH,
            )
        )

    if not formatted:
        return "None"

    return ", ".join(
        formatted
    )


# ============================================================================
# AI-CONTEXT SELECTION
# ============================================================================


def _select_unknown_columns_for_ai(
    unknown_columns: list[str],
) -> list[str]:
    """
    Select a bounded deterministic subset of unresolved columns.

    Exact source names are preserved.

    Research-relevant names receive priority, but every omitted column is
    still safely represented as unresolved by the Python verification layer.
    """

    unique_columns: list[str] = []
    seen: set[str] = set()

    for column in unknown_columns:

        original_name = str(
            column
        )

        if not original_name.strip():
            continue

        lookup_key = _normalize_source_key(
            original_name
        )

        if lookup_key in seen:
            continue

        seen.add(
            lookup_key
        )

        # Preserve the exact source-column name.
        unique_columns.append(
            original_name
        )

    if len(unique_columns) <= _MAX_UNKNOWN_COLUMNS_FOR_AI:
        return unique_columns

    useful_keywords = (
        "oxygen",
        "ph",
        "nitrate",
        "abundance",
        "edna",
        "species",
        "taxon",
        "sampling",
        "station",
        "chlorophyll",
        "cphl",
        "temperature",
        "salinity",
        "depth",
        "latitude",
        "longitude",
    )

    prioritized: list[str] = []
    remaining: list[str] = []

    for column in unique_columns:

        normalized = _normalize_text(
            column
        )

        if any(
            keyword in normalized
            for keyword in useful_keywords
        ):
            prioritized.append(
                column
            )

        else:
            remaining.append(
                column
            )

    return (
        prioritized
        + remaining
    )[:_MAX_UNKNOWN_COLUMNS_FOR_AI]


# ============================================================================
# PROMPT CONSTRUCTION
# ============================================================================


def _build_prompt(
    unknown_columns: list[str],
    sample_values: dict[str, list[Any]] | None = None,
    missing_required: list[str] | None = None,
    already_matched: dict[str, str] | None = None,
) -> str:
    """
    Build a compact, deterministic AI schema-assistance prompt.

    AI is asked for semantic suggestions only.
    """

    sample_map = sample_values or {}

    selected_unknown_columns = (
        _select_unknown_columns_for_ai(
            unknown_columns
        )
    )

    columns_description: list[str] = []

    for column_name in selected_unknown_columns:

        bounded_name = _truncate_text(
            column_name,
            _MAX_COLUMN_NAME_LENGTH,
        )

        # Try exact source name first.
        samples = sample_map.get(
            column_name
        )

        # Defensive fallback for callers that keyed samples using trimmed
        # names rather than the exact source header.
        if samples is None:
            samples = sample_map.get(
                column_name.strip()
            )

        formatted_samples = (
            _format_sample_values(
                samples
            )
        )

        columns_description.append(
            f"- source column: {bounded_name!r} | "
            f"samples: [{formatted_samples}]"
        )

    columns_text = (
        "\n".join(
            columns_description
        )
        if columns_description
        else "None"
    )

    allowed_fields = ", ".join(
        constants.ALL_CANONICAL_COLUMNS
    )

    if missing_required:

        missing_text = (
            "Currently missing canonical fields: "
            + ", ".join(
                str(field).strip().lower()
                for field in missing_required
            )
        )

    else:

        missing_text = (
            "Currently missing canonical fields: none provided."
        )

    if already_matched:

        locked_fields = sorted(
            {
                str(value).strip().lower()
                for value in already_matched.values()
                if str(value).strip()
            }
        )

        if locked_fields:

            locked_text = (
                "Deterministically assigned canonical fields "
                "(NEVER reuse): "
                + ", ".join(
                    locked_fields
                )
            )

        else:

            locked_text = (
                "No deterministic canonical fields were provided."
            )

    else:

        locked_text = (
            "No deterministic canonical mappings were provided."
        )

    return f"""
You are AquaLink AI #1, a schema-assistance component for marine research
datasets.

Your ONLY task is to suggest strong semantic mappings for unresolved source
columns.

You are NOT responsible for:
- deciding overall dataset compatibility;
- deciding module availability;
- preprocessing data;
- cleaning values;
- making scientific conclusions.

Python performs all final decisions.

ALLOWED CANONICAL FIELDS:
{allowed_fields}

{missing_text}

{locked_text}

STRICT RULES:

1. Return ONLY strong, defensible mappings.
2. You may return fewer mappings than unresolved columns.
3. Omit uncertain columns instead of guessing.
4. "unknown" is always acceptable.
5. Never invent a canonical field.
6. Never use a canonical field outside the allowed list.
7. Never reuse a deterministic canonical field.
8. Never assign one canonical field to multiple source columns.
9. Preserve the source column name exactly as provided.
10. Do not infer scientific meaning from formatting alone.
11. Sample values are supporting evidence only.
12. Do not invent units.
13. Do not make ecological or causal claims.

SEMANTIC SAFETY:

Treat these modifiers as strong evidence AGAINST automatic mapping:

id, code, type, count, number, quantity, index, key,
method, protocol, procedure, technique

Examples:

"species_id" -> DO NOT map to species_name
"species_count" -> DO NOT map to species_name
"sampling_method" -> DO NOT map to observation_date
"temperature_method" -> DO NOT map to water_temperature_celsius
"location_type" -> DO NOT map to location_name

CONFIDENCE:

- confidence must be between 0.0 and 1.0;
- return only mappings with confidence >= {_MIN_AI_ACCEPTANCE_CONFIDENCE};
- otherwise omit the mapping.

OUTPUT:

Return ONLY one JSON object:

{{
  "mappings": [
    {{
      "original_name": "exact unresolved source column name",
      "suggested_canonical_name": "canonical_field_or_unknown",
      "confidence": 0.0,
      "reasoning": "very short reason"
    }}
  ]
}}

Return at most {_MAX_AI_RESPONSE_MAPPINGS} mappings.

UNRESOLVED SOURCE COLUMNS:

{columns_text}
""".strip()


# ============================================================================
# DETERMINISTIC REJECTION HELPERS
# ============================================================================


def _build_unknown_suggestion(
    original_name: str,
    reasoning: str,
) -> ColumnSuggestion:
    """
    Build a deterministic rejected/unknown suggestion.
    """

    return ColumnSuggestion(
        original_name=original_name,
        suggested_canonical_name="unknown",
        confidence=0.0,
        reasoning=_truncate_text(
            reasoning,
            _MAX_REASONING_LENGTH,
        ),
    )


def _has_disqualifying_modifier(
    column_name: str,
) -> bool:
    """
    Detect semantic modifiers that make automatic mapping unsafe.

    Uses the same centralized vocabulary as compatibility_service.py.
    """

    normalized = (
        str(column_name)
        .strip()
        .lower()
    )

    for separator in (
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
    ):
        normalized = normalized.replace(
            separator,
            " ",
        )

    words = normalized.split()

    disqualifying_words = {
        str(word).strip().lower()
        for word in (
            constants.DISQUALIFYING_MODIFIER_WORDS
        )
    }

    return any(
        word in disqualifying_words
        for word in words
    )


# ============================================================================
# GEMINI MAPPING INDEX
# ============================================================================


def _normalize_mapping_index(
    response_data: GeminiSchemaMappingResponse,
) -> dict[str, Any]:
    """
    Build a case-insensitive source-column mapping index.

    Duplicate Gemini responses for the same source column are ignored after
    the first occurrence.

    This index is for comparison only; original source names remain intact.
    """

    mapping_dict: dict[str, Any] = {}

    for mapping in response_data.mappings:

        original_name = str(
            mapping.original_name
        )

        if not original_name.strip():
            continue

        key = _normalize_source_key(
            original_name
        )

        if key in mapping_dict:
            continue

        mapping_dict[
            key
        ] = mapping

    return mapping_dict


# ============================================================================
# PYTHON VERIFICATION GATE
# ============================================================================


def _validate_suggestions(
    response_data: GeminiSchemaMappingResponse,
    unknown_columns: list[str],
    already_matched: dict[str, str] | None = None,
) -> list[ColumnSuggestion]:
    """
    Deterministically validate every Gemini mapping.

    Gemini output is treated as untrusted input.

    Validation rules
    -----------------

    1. Source column must belong to the unresolved set.
    2. Target must be an allowed canonical field or "unknown".
    3. Deterministic mappings cannot be overwritten.
    4. AI cannot reuse a canonical target.
    5. Semantic modifiers invalidate automatic mapping.
    6. Confidence must be finite and within [0, 1].
    7. Confidence below the configured threshold is rejected.
    8. Every unresolved source column receives one final suggestion.
    9. Omitted mappings become "unknown".
    """

    allowed_canonical = {
        str(field).strip().lower()
        for field in constants.ALL_CANONICAL_COLUMNS
    }

    claimed_canonical = {
        str(value).strip().lower()
        for value in (
            (
                already_matched
                or {}
            ).values()
        )
        if str(value).strip()
    }

    # Deterministically assigned fields are locked.
    assigned_in_run = set(
        claimed_canonical
    )

    mapping_dict = _normalize_mapping_index(
        response_data
    )

    validated: list[
        ColumnSuggestion
    ] = []

    seen_unknown_columns: set[str] = set()

    for source_column in unknown_columns:

        # IMPORTANT:
        # Preserve the exact original source-column name.
        original_name = str(
            source_column
        )

        if not original_name.strip():
            continue

        source_key = _normalize_source_key(
            original_name
        )

        if source_key in seen_unknown_columns:
            continue

        seen_unknown_columns.add(
            source_key
        )

        mapping = mapping_dict.get(
            source_key
        )

        # --------------------------------------------------------------------
        # No AI mapping
        # --------------------------------------------------------------------

        if mapping is None:

            validated.append(
                _build_unknown_suggestion(
                    original_name=original_name,
                    reasoning=(
                        "No strong AI mapping was returned; "
                        "the source column remains unresolved."
                    ),
                )
            )

            continue

        # --------------------------------------------------------------------
        # Normalize proposed canonical target
        # --------------------------------------------------------------------

        suggested_canonical = (
            str(
                mapping.suggested_canonical_name
            )
            .strip()
            .lower()
        )

        # --------------------------------------------------------------------
        # Validate confidence
        # --------------------------------------------------------------------

        numeric_confidence = _safe_float(
            mapping.confidence
        )

        if numeric_confidence is None:

            validated.append(
                _build_unknown_suggestion(
                    original_name=original_name,
                    reasoning=(
                        "AI returned an invalid confidence value."
                    ),
                )
            )

            continue

        confidence = max(
            0.0,
            min(
                1.0,
                numeric_confidence,
            ),
        )

        reasoning = (
            str(
                mapping.reasoning
            ).strip()
            if mapping.reasoning
            else ""
        )

        reasoning = _truncate_text(
            reasoning,
            _MAX_REASONING_LENGTH,
        )

        # --------------------------------------------------------------------
        # Explicit unknown
        # --------------------------------------------------------------------

        if suggested_canonical == "unknown":

            validated.append(
                _build_unknown_suggestion(
                    original_name=original_name,
                    reasoning=(
                        reasoning
                        or (
                            "AI could not identify a safe "
                            "canonical match."
                        )
                    ),
                )
            )

            continue

        # --------------------------------------------------------------------
        # Unsupported canonical field
        # --------------------------------------------------------------------

        if suggested_canonical not in allowed_canonical:

            validated.append(
                _build_unknown_suggestion(
                    original_name=original_name,
                    reasoning=(
                        "AI suggested a canonical field that is not "
                        "part of AquaLink's approved schema."
                    ),
                )
            )

            continue

        # --------------------------------------------------------------------
        # Deterministic mapping lock
        # --------------------------------------------------------------------

        if suggested_canonical in claimed_canonical:

            validated.append(
                _build_unknown_suggestion(
                    original_name=original_name,
                    reasoning=(
                        f"Canonical field '{suggested_canonical}' "
                        "is already assigned deterministically."
                    ),
                )
            )

            continue

        # --------------------------------------------------------------------
        # Duplicate AI target protection
        # --------------------------------------------------------------------

        if suggested_canonical in assigned_in_run:

            validated.append(
                _build_unknown_suggestion(
                    original_name=original_name,
                    reasoning=(
                        f"Canonical field '{suggested_canonical}' "
                        "was already assigned to another source column."
                    ),
                )
            )

            continue

        # --------------------------------------------------------------------
        # Semantic safety
        # --------------------------------------------------------------------

        if _has_disqualifying_modifier(
            original_name
        ):

            validated.append(
                _build_unknown_suggestion(
                    original_name=original_name,
                    reasoning=(
                        "The source column contains a semantic modifier "
                        "that makes automatic mapping unsafe."
                    ),
                )
            )

            continue

        # --------------------------------------------------------------------
        # Conservative confidence gate
        # --------------------------------------------------------------------

        if (
            confidence
            < _MIN_AI_ACCEPTANCE_CONFIDENCE
        ):

            validated.append(
                _build_unknown_suggestion(
                    original_name=original_name,
                    reasoning=(
                        f"AI confidence {confidence:.2f} is below "
                        f"the required threshold "
                        f"{_MIN_AI_ACCEPTANCE_CONFIDENCE:.2f}."
                    ),
                )
            )

            continue

        # --------------------------------------------------------------------
        # ACCEPTED AI MAPPING
        # --------------------------------------------------------------------

        assigned_in_run.add(
            suggested_canonical
        )

        validated.append(
            ColumnSuggestion(
                original_name=original_name,
                suggested_canonical_name=(
                    suggested_canonical
                ),
                confidence=confidence,
                reasoning=(
                    reasoning
                    or (
                        "AI suggested a high-confidence "
                        "canonical schema match."
                    )
                ),
            )
        )

    return validated


# ============================================================================
# GEMINI RESPONSE PARSING
# ============================================================================


def _parse_gemini_response(
    response: Any,
) -> GeminiSchemaMappingResponse:
    """
    Parse Gemini structured output safely.

    Preferred order:

        1. response.parsed
        2. response.text
        3. model-like parsed object

    The returned value is always validated through the AquaLink Pydantic
    contract.
    """

    parsing_errors: list[str] = []

    # ------------------------------------------------------------------------
    # 1. SDK-provided parsed representation
    # ------------------------------------------------------------------------

    parsed = getattr(
        response,
        "parsed",
        None,
    )

    if isinstance(
        parsed,
        GeminiSchemaMappingResponse,
    ):
        return parsed

    if isinstance(
        parsed,
        dict,
    ):

        try:

            return GeminiSchemaMappingResponse.model_validate(
                parsed
            )

        except Exception as exc:

            parsing_errors.append(
                (
                    "Structured parsed dictionary validation failed: "
                    f"{type(exc).__name__}"
                )
            )

    # Some SDK versions may return a model-like object.
    model_dump = getattr(
        parsed,
        "model_dump",
        None,
    )

    if callable(
        model_dump
    ):

        try:

            dumped = model_dump()

            if isinstance(
                dumped,
                dict,
            ):

                return GeminiSchemaMappingResponse.model_validate(
                    dumped
                )

        except Exception as exc:

            parsing_errors.append(
                (
                    "Structured parsed object validation failed: "
                    f"{type(exc).__name__}"
                )
            )

    # ------------------------------------------------------------------------
    # 2. Raw text fallback
    # ------------------------------------------------------------------------

    response_text = getattr(
        response,
        "text",
        None,
    )

    if response_text:

        cleaned_text = _strip_json_code_fence(
            str(
                response_text
            )
        )

        if cleaned_text:

            try:

                payload = json.loads(
                    cleaned_text
                )

                if not isinstance(
                    payload,
                    dict,
                ):
                    raise ValueError(
                        "Gemini JSON response must be an object."
                    )

                return GeminiSchemaMappingResponse.model_validate(
                    payload
                )

            except json.JSONDecodeError as exc:

                parsing_errors.append(
                    (
                        "Gemini text was not valid JSON: "
                        f"{type(exc).__name__}"
                    )
                )

            except Exception as exc:

                parsing_errors.append(
                    (
                        "Gemini text did not match the AI schema: "
                        f"{type(exc).__name__}"
                    )
                )

    # ------------------------------------------------------------------------
    # 3. Fail safely
    # ------------------------------------------------------------------------

    detail = (
        "; ".join(
            parsing_errors[:3]
        )
        if parsing_errors
        else (
            "Gemini returned no usable schema-assistance response."
        )
    )

    raise ValueError(
        "Gemini schema assistance response could not be parsed: "
        f"{detail}"
    )


# ============================================================================
# PUBLIC ENTRY POINT
# ============================================================================


def get_schema_suggestions(
    unknown_columns: list[str],
    sample_values: dict[
        str,
        list[Any],
    ]
    | None = None,
    missing_required: list[str]
    | None = None,
    already_matched: dict[
        str,
        str,
    ]
    | None = None,
) -> AISchemaSuggestions:
    """
    Obtain advisory AI schema suggestions.

    The function is fail-safe:

        disabled
            -> structured disabled result

        missing key
            -> structured no_key result

        no unresolved columns
            -> structured skipped result

        Gemini error
            -> structured failed result

        valid Gemini response
            -> Python-verified suggestions

    At most ONE Gemini request is attempted.
    """

    # =========================================================================
    # 1. FEATURE FLAG
    # =========================================================================

    if not settings.ENABLE_AI_SCHEMA_ASSISTANCE:

        return AISchemaSuggestions(
            status="disabled",
            message=(
                "AI schema assistance is disabled in configuration."
            ),
        )

    # =========================================================================
    # 2. API KEY
    # =========================================================================

    api_key = (
        settings.GEMINI_API_KEY.strip()
        if settings.GEMINI_API_KEY
        else ""
    )

    if not api_key:

        return AISchemaSuggestions(
            status="no_key",
            message=(
                "Gemini API key is not configured."
            ),
        )

    # =========================================================================
    # 3. NORMALIZE EMPTY CHECK ONLY
    #
    # IMPORTANT:
    # Do NOT replace the original source-column strings with stripped versions.
    # The exact source names must survive the AI -> verification -> merge path.
    # =========================================================================

    source_columns = [
        str(column)
        for column in unknown_columns
        if str(column).strip()
    ]

    if not source_columns:

        return AISchemaSuggestions(
            status="skipped",
            message=(
                "No unknown columns require AI analysis."
            ),
        )

    # =========================================================================
    # 4. BUILD PROMPT
    # =========================================================================

    prompt = _build_prompt(
        unknown_columns=source_columns,
        sample_values=sample_values,
        missing_required=missing_required,
        already_matched=already_matched,
    )

    # =========================================================================
    # 5. SINGLE GEMINI REQUEST
    # =========================================================================

    client = None

    try:

        from google import genai
        from google.genai import types

        timeout_ms = int(
            max(
                1000.0,
                float(
                    settings.GEMINI_TIMEOUT_SECONDS
                )
                * 1000.0,
            )
        )

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=timeout_ms,
            ),
        )

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=(
                    _GEMINI_SCHEMA_MAPPING_TRANSPORT_SCHEMA
                ),
                temperature=0.0,
                max_output_tokens=(
                    _GEMINI_MAX_OUTPUT_TOKENS
                ),
            ),
        )

        # =====================================================================
        # 6. PARSE STRUCTURED RESPONSE
        # =====================================================================

        parsed_response = _parse_gemini_response(
            response
        )

        # =====================================================================
        # 7. PYTHON VERIFICATION GATE
        # =====================================================================

        validated_suggestions = (
            _validate_suggestions(
                response_data=parsed_response,
                unknown_columns=source_columns,
                already_matched=already_matched,
            )
        )

        # =====================================================================
        # 8. RESULT METADATA
        # =====================================================================

        accepted_count = sum(
            1
            for suggestion
            in validated_suggestions
            if (
                suggestion.suggested_canonical_name
                != "unknown"
            )
        )

        return AISchemaSuggestions(
            status="success",
            suggestions=validated_suggestions,
            model_used=settings.GEMINI_MODEL,
            message=(
                "AI schema assistance completed with "
                f"{accepted_count} verified mapping(s)."
            ),
        )

    except Exception as exc:

        # =====================================================================
        # FAIL-SAFE BEHAVIOR
        # =====================================================================

        logger.warning(
            "Gemini schema assistance unavailable: %s: %s",
            type(exc).__name__,
            str(exc),
        )

        logger.debug(
            "Gemini schema assistance failure details.",
            exc_info=True,
        )

        return AISchemaSuggestions(
            status="failed",
            message=(
                "AI schema assistance was unavailable; "
                "deterministic compatibility remains authoritative."
            ),
            model_used=settings.GEMINI_MODEL,
        )

    finally:

        # =====================================================================
        # 9. RELEASE GEMINI CLIENT RESOURCES
        # =====================================================================

        if client is not None:

            try:
                client.close()

            except Exception:

                logger.debug(
                    "Failed to close Gemini client cleanly.",
                    exc_info=True,
                )