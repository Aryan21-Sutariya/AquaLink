"""
AquaLink researcher recommendation service.

AI #2 provides dataset-specific, researcher-facing next-step
recommendations after deterministic ingestion completes.

Pipeline
--------

    upload
      ↓
    validation
      ↓
    deterministic compatibility
      ↓
    optional AI #1 schema assistance
      ↓
    Python verification gate
      ↓
    preprocessing
      ↓
    summary / quality analysis
      ↓
    deterministic visualizations
      ↓
    AI #2 researcher recommendations
      ↓
    Python structural validation
      ↓
    deterministic safety validation
      ↓
    deterministic evidence reconstruction
      ↓
    semantic deduplication
      ↓
    diversity-aware recommendation selection
      ↓
    deterministic completion
      ↓
    RecommendationResult
      ↓
    final API response

Production guarantees
---------------------

- At most ONE Gemini generation request per invocation.
- No DataFrame is sent to Gemini.
- Only compact deterministic evidence is sent to Gemini.
- Gemini is advisory only.
- Gemini cannot modify dataset contents.
- Gemini cannot modify compatibility decisions.
- Gemini cannot modify preprocessing decisions.
- Gemini cannot execute code or models.
- Gemini cannot recommend an unavailable module as usable.
- Gemini cannot invent canonical fields.
- Gemini cannot create trusted evidence.
- AI evidence is never trusted.
- Backend deterministically reconstructs evidence.
- Invalid AI recommendations are discarded individually.
- Semantically duplicate recommendations are discarded.
- Recommendations are selected with category/topic diversity.
- Deterministic recommendations fill missing slots.
- Final recommendations are limited to three or four items.
- Gemini failure never fails ingestion.

Research-quality rule
---------------------

Every recommendation must answer:

    "What is the most useful next thing this researcher should do
     with THIS dataset, and why?"

The recommendation layer therefore prioritizes:

    1. Important remaining data-quality risks.
    2. Strong multi-field analytical opportunities.
    3. Spatial / temporal / species investigations.
    4. Useful unresolved research fields.
    5. Genuine missing-module expansion.
    6. Modeling only when clearly justified.

Deterministic backend logic owns facts.
Gemini owns wording and prioritization only.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from app.core import constants
from app.core.config import settings
from app.schemas.compatibility import CompatibilityResult
from app.schemas.preprocessing import PreprocessingResult
from app.schemas.recommendation import (
    RecommendationAIResponse,
    RecommendationEvidence,
    RecommendationItem,
    RecommendationResult,
)
from app.schemas.summary import SummaryResult
from app.schemas.validation import DatasetValidationResult
from app.schemas.visualization import VisualizationResult


logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION
# ============================================================================

_MIN_RECOMMENDATIONS = 3
_MAX_RECOMMENDATIONS = 4

# Public API contract.
_MIN_ALLOWED_RECOMMENDATIONS = 3
_MAX_ALLOWED_RECOMMENDATIONS = 4

_MIN_MODELING_ROWS = 30
_MIN_MODEL_PREDICTORS = 2

_MISSING_HIGH_THRESHOLD = 10.0
_MISSING_MEDIUM_THRESHOLD = 3.0

_DUPLICATE_HIGH_THRESHOLD = 10.0
_DUPLICATE_MEDIUM_THRESHOLD = 2.0

_MAX_UNKNOWN_COLUMNS_IN_EVIDENCE = 8
_MAX_MISSING_METRICS_IN_EVIDENCE = 8
_MAX_VISUALIZATIONS_IN_EVIDENCE = 8

_MAX_AI_RECOMMENDATION_TEXT = 1000
_MAX_AI_REASONING_LENGTH = 600

# Final recommendation diversity limits.
#
# These prevent the AI from filling all four slots with essentially
# the same type of recommendation.
_MAX_DATA_QUALITY_RECOMMENDATIONS = 1
_MAX_SCHEMA_REVIEW_RECOMMENDATIONS = 1
_MAX_MODULE_EXPANSION_RECOMMENDATIONS = 1
_MAX_ANALYSIS_RECOMMENDATIONS = 2
_MAX_MODELING_RECOMMENDATIONS = 1

_IMPORTANT_UNKNOWN_TERMS = (
    "oxygen",
    "ph",
    "nitrate",
    "abundance",
    "edna",
    "sampling",
    "station",
    "chlorophyll",
    "cphl",
    "biomass",
    "count",
    "density",
    "measurement",
)

_IGNORABLE_UNKNOWN_TERMS = (
    "unused",
    "empty",
    "blank",
)

_GENERIC_PHRASES = (
    "clean your data",
    "improve data quality",
    "analyze your data",
    "use machine learning",
    "use ai",
    "visualize your data",
    "collect more data",
    "perform further analysis",
    "conduct further analysis",
    "analyze the dataset",
    "explore the dataset",
    "analyze your dataset",
    "explore your data",
)

_UNSAFE_CLAIM_PHRASES = (
    "proves that",
    "proves a",
    "definitively shows",
    "definitely causes",
    "is proven to cause",
    "guarantees",
    "guaranteed best model",
    "certainly predicts",
    "will definitely predict",
    "always predicts",
    "causes",
    "will cause",
    "proven relationship",
    "definitive relationship",
)

# AI must not fabricate a recovery pathway that is not present in the
# deterministic evidence supplied to it.
#
# Example of an invalid recommendation:
#
#     "recover missing values from sampling notes"
#
# because the backend does not provide evidence that sampling notes exist.
_UNSUPPORTED_RECOVERY_PHRASES = (
    "sampling notes",
    "auxiliary columns",
    "auxiliary data",
    "external records",
    "external record",
    "external database",
    "external databases",
    "laboratory records",
    "lab records",
    "metadata source",
    "metadata sources",
    "other source records",
)

_ALLOWED_EVIDENCE_SOURCES = {
    "validation",
    "compatibility",
    "preprocessing",
    "summary",
    "visualization",
}

_ALLOWED_CATEGORIES = {
    "data_quality",
    "analysis",
    "modeling",
    "module_expansion",
    "schema_review",
}

_ALLOWED_PRIORITIES = {
    "high",
    "medium",
    "low",
}


# ============================================================================
# GEMINI TRANSPORT SCHEMA
# ============================================================================

_GEMINI_RECOMMENDATION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "recommendations": {
            "type": "array",
            "minItems": _MIN_RECOMMENDATIONS,
            "maxItems": _MAX_RECOMMENDATIONS,
            "items": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                    },
                    "category": {
                        "type": "string",
                        "enum": [
                            "data_quality",
                            "analysis",
                            "modeling",
                            "module_expansion",
                            "schema_review",
                        ],
                    },
                    "priority": {
                        "type": "string",
                        "enum": [
                            "high",
                            "medium",
                            "low",
                        ],
                    },
                    "reason": {
                        "type": "string",
                    },
                    "action": {
                        "type": "string",
                    },
                    "expected_benefit": {
                        "type": "string",
                    },
                    "module": {
                        "type": "string",
                    },
                    "suggested_model": {
                        "type": "string",
                    },
                    "target_field": {
                        "type": "string",
                    },
                },
                "required": [
                    "title",
                    "category",
                    "priority",
                    "reason",
                    "action",
                    "expected_benefit",
                ],
            },
        },
    },
    "required": [
        "recommendations",
    ],
}

_ALLOWED_AI_ROOT_KEYS = {
    "recommendations",
}

_ALLOWED_AI_RECOMMENDATION_KEYS = {
    "title",
    "category",
    "priority",
    "reason",
    "action",
    "expected_benefit",
    "module",
    "suggested_model",
    "target_field",
}


# ============================================================================
# TEXT HELPERS
# ============================================================================


def _normalize_text(value: Any) -> str:
    """Normalize whitespace and casing."""

    return " ".join(
        str(value).strip().lower().split()
    )


def _contains_any_phrase(
    text: str,
    phrases: tuple[str, ...],
) -> bool:
    """Return True when normalized text contains a forbidden phrase."""

    normalized = _normalize_text(text)

    return any(
        phrase in normalized
        for phrase in phrases
    )


def _combined_recommendation_text(
    recommendation: RecommendationItem,
) -> str:
    """Combine all researcher-facing fields."""

    return _normalize_text(
        " ".join(
            [
                recommendation.title,
                recommendation.reason,
                recommendation.action,
                recommendation.expected_benefit,
            ]
        )
    )


def _safe_text(
    value: Any,
    max_length: int,
) -> str:
    """Return bounded researcher-facing text."""

    text = str(value).strip()

    if len(text) <= max_length:
        return text

    return text[:max_length].rstrip() + "..."


def _priority_rank(
    priority: str,
) -> int:
    """Return deterministic priority rank."""

    return {
        "high": 3,
        "medium": 2,
        "low": 1,
    }.get(
        priority,
        0,
    )


# ============================================================================
# CONFIGURATION HELPERS
# ============================================================================


def _get_recommendation_count_range() -> tuple[int, int]:
    """
    Resolve configured recommendation bounds.

    Public contract is always:

        3 <= count <= 4
    """

    try:
        minimum = int(
            settings.MIN_AI_RECOMMENDATIONS
        )
    except (
        TypeError,
        ValueError,
        AttributeError,
    ):
        minimum = _MIN_RECOMMENDATIONS

    try:
        maximum = int(
            settings.MAX_AI_RECOMMENDATIONS
        )
    except (
        TypeError,
        ValueError,
        AttributeError,
    ):
        maximum = _MAX_RECOMMENDATIONS

    minimum = max(
        _MIN_ALLOWED_RECOMMENDATIONS,
        min(
            minimum,
            _MAX_ALLOWED_RECOMMENDATIONS,
        ),
    )

    maximum = max(
        _MIN_ALLOWED_RECOMMENDATIONS,
        min(
            maximum,
            _MAX_ALLOWED_RECOMMENDATIONS,
        ),
    )

    if minimum > maximum:
        minimum, maximum = maximum, minimum

    return (
        minimum,
        maximum,
    )


def _get_gemini_timeout_seconds() -> int:
    """Resolve a bounded Gemini timeout."""

    try:
        configured = int(
            settings.GEMINI_RECOMMENDATION_TIMEOUT_SECONDS
        )
    except (
        TypeError,
        ValueError,
        AttributeError,
    ):
        configured = 35

    return max(
        15,
        min(
            configured,
            60,
        ),
    )


# ============================================================================
# COMPATIBILITY HELPERS
# ============================================================================


def _detected_fields(
    compatibility_result: CompatibilityResult,
) -> set[str]:
    """Return canonical fields accepted by compatibility."""

    return {
        column.detected_as
        for column in compatibility_result.detected_columns
        if column.detected_as != "unknown"
    }


def _available_modules(
    compatibility_result: CompatibilityResult,
) -> set[str]:
    """Return currently available modules."""

    return set(
        compatibility_result.available_modules
    )


def _field_is_detected(
    compatibility_result: CompatibilityResult,
    field: str,
) -> bool:
    """Return whether a canonical field is detected."""

    return field in _detected_fields(
        compatibility_result
    )


def _field_is_referenced(
    text: str,
    field: str,
) -> bool:
    """Return whether a canonical field is meaningfully referenced."""

    normalized_text = _normalize_text(text)
    normalized_field = _normalize_text(field)

    if normalized_field in normalized_text:
        return True

    readable = normalized_field.replace(
        "_",
        " ",
    )

    return readable in normalized_text


# ============================================================================
# UNKNOWN COLUMN HELPERS
# ============================================================================


def _important_unknown_columns(
    compatibility_result: CompatibilityResult,
) -> list[str]:
    """
    Rank unresolved columns by probable research usefulness.

    Unknown columns are NEVER automatically interpreted.
    """

    scored: list[
        tuple[int, str]
    ] = []

    for column in compatibility_result.unknown_columns:

        normalized = _normalize_text(
            column
        )

        if any(
            term in normalized
            for term in _IGNORABLE_UNKNOWN_TERMS
        ):
            score = 0

        elif any(
            term in normalized
            for term in _IMPORTANT_UNKNOWN_TERMS
        ):
            score = 3

        else:
            score = 1

        scored.append(
            (
                score,
                column,
            )
        )

    scored.sort(
        key=lambda item: (
            -item[0],
            item[1].lower(),
        )
    )

    return [
        column
        for score, column in scored
        if score > 0
    ]


# ============================================================================
# MISSINGNESS HELPERS
# ============================================================================


def _remaining_missing_metrics(
    validation_result: DatasetValidationResult,
    preprocessing_result: PreprocessingResult,
) -> list[dict[str, Any]]:
    """
    Return authoritative post-preprocessing missingness metrics.

    The preprocessing result is preferred because it reflects the actual
    final dataset seen by downstream modules.
    """

    rows_after = int(
        preprocessing_result.rows_after
    )

    metrics: list[
        dict[str, Any]
    ] = []

    for column in preprocessing_result.columns_processed:

        remaining = int(
            column.remaining_missing_values
        )

        if remaining <= 0:
            continue

        percentage = (
            (
                remaining
                / rows_after
            )
            * 100.0
            if rows_after > 0
            else 0.0
        )

        metrics.append(
            {
                "column": column.column_name,
                "count": remaining,
                "percentage": round(
                    percentage,
                    2,
                ),
            }
        )

    if not metrics:

        for column in validation_result.columns:

            if column.missing_count <= 0:
                continue

            metrics.append(
                {
                    "column": column.column_name,
                    "count": int(
                        column.missing_count
                    ),
                    "percentage": round(
                        column.missing_percentage,
                        2,
                    ),
                }
            )

    metrics.sort(
        key=lambda item: (
            -float(
                item["percentage"]
            ),
            -int(
                item["count"]
            ),
            str(
                item["column"]
            ).lower(),
        )
    )

    return metrics


def _missing_metric_for_column(
    validation_result: DatasetValidationResult,
    preprocessing_result: PreprocessingResult,
    column_name: str,
) -> dict[str, Any] | None:
    """Return remaining-missingness evidence for one column."""

    target = _normalize_text(
        column_name
    )

    for metric in _remaining_missing_metrics(
        validation_result,
        preprocessing_result,
    ):

        if (
            _normalize_text(
                metric["column"]
            )
            == target
        ):
            return metric

    return None


def _top_remaining_missing(
    validation_result: DatasetValidationResult,
    preprocessing_result: PreprocessingResult,
) -> dict[str, Any] | None:
    """Return the strongest remaining missingness issue."""

    metrics = _remaining_missing_metrics(
        validation_result,
        preprocessing_result,
    )

    return (
        metrics[0]
        if metrics
        else None
    )


# ============================================================================
# EVIDENCE HELPERS
# ============================================================================


def _evidence(
    metric: str,
    value: str,
    source: str,
) -> RecommendationEvidence:
    """Create trusted deterministic evidence."""

    normalized_source = _normalize_text(
        source
    )

    if normalized_source not in _ALLOWED_EVIDENCE_SOURCES:
        raise ValueError(
            "Unsupported recommendation evidence source: "
            f"{source}"
        )

    return RecommendationEvidence(
        metric=str(metric),
        value=str(value),
        source=normalized_source,
    )


def _deduplicate_evidence(
    evidence: list[RecommendationEvidence],
) -> list[RecommendationEvidence]:
    """Remove duplicate evidence while preserving order."""

    seen: set[
        tuple[str, str, str]
    ] = set()

    unique: list[
        RecommendationEvidence
    ] = []

    for item in evidence:

        key = (
            _normalize_text(
                item.metric
            ),
            _normalize_text(
                item.value
            ),
            _normalize_text(
                item.source
            ),
        )

        if key in seen:
            continue

        seen.add(key)
        unique.append(item)

    return unique[:5]


# ============================================================================
# COMPACT AI EVIDENCE
# ============================================================================


def _build_evidence(
    validation_result: DatasetValidationResult,
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
    summary_result: SummaryResult,
    visualization_result: VisualizationResult,
) -> dict[str, Any]:
    """
    Build bounded deterministic evidence for Gemini.

    No DataFrame or raw dataset contents are sent.
    """

    missing_metrics = _remaining_missing_metrics(
        validation_result=validation_result,
        preprocessing_result=preprocessing_result,
    )

    important_unknowns = _important_unknown_columns(
        compatibility_result
    )

    detected_fields = sorted(
        _detected_fields(
            compatibility_result
        )
    )

    visualization_names = [
        visualization.plot_type
        for visualization in (
            visualization_result.visualizations
        )
    ]

    return {
        "dataset": {
            "filename": validation_result.filename,
            "original_rows": int(
                validation_result.total_rows
            ),
            "original_columns": int(
                validation_result.total_columns
            ),
            "final_rows": int(
                preprocessing_result.rows_after
            ),
            "final_columns": int(
                preprocessing_result.columns_after
            ),
        },
        "quality": {
            "score": float(
                summary_result.dataset_overview.quality_score
            ),
            "level": str(
                summary_result.dataset_overview.quality_level
            ),
        },
        "compatibility": {
            "module_coverage": round(
                float(
                    compatibility_result.compatibility_score
                ),
                3,
            ),
            "available_modules": list(
                compatibility_result.available_modules
            ),
            "missing_modules": list(
                compatibility_result.missing_modules
            ),
            "detected_fields": detected_fields,
            "important_unknown_columns": important_unknowns[
                :_MAX_UNKNOWN_COLUMNS_IN_EVIDENCE
            ],
        },
        "preprocessing": {
            "duplicate_rows_removed": int(
                preprocessing_result.duplicate_rows_removed
            ),
            "empty_rows_removed": int(
                preprocessing_result.empty_rows_removed
            ),
            "empty_columns_removed": int(
                preprocessing_result.empty_columns_removed
            ),
            "remaining_missing_values": missing_metrics[
                :_MAX_MISSING_METRICS_IN_EVIDENCE
            ],
        },
        "visualizations": {
            "status": visualization_result.status,
            "plot_types": visualization_names[
                :_MAX_VISUALIZATIONS_IN_EVIDENCE
            ],
            "count": len(
                visualization_result.visualizations
            ),
        },
    }


# ============================================================================
# GEMINI PROMPT
# ============================================================================


def _build_prompt(
    evidence: dict[str, Any],
) -> str:
    """Build a compact evidence-grounded recommendation prompt."""

    minimum, maximum = (
        _get_recommendation_count_range()
    )

    evidence_json = json.dumps(
        evidence,
        separators=(
            ",",
            ":",
        ),
        ensure_ascii=True,
    )

    return f"""
You are AquaLink's researcher-support recommendation assistant.

Generate {minimum} to {maximum} high-value next actions for the researcher
who has uploaded THIS dataset.

Your responsibility is limited to:
- prioritization;
- wording;
- practical next actions.

The deterministic backend owns all factual evidence.

STRICT RULES:

1. Return {minimum} to {maximum} recommendations.
2. Every recommendation must be specifically useful for THIS dataset.
3. Use ONLY the supplied deterministic evidence.
4. Never invent measurements, percentages, fields, modules, values, or
   scientific relationships.
5. Never claim causality, proof, certainty, or guaranteed predictive success.
6. Never recommend an unavailable module as usable.
7. module may reference ONLY a currently available AquaLink module.
8. target_field may reference ONLY a detected canonical field.
9. Do not force machine learning.
10. Do not recommend imputation unless explicitly supported by the evidence.
11. Prefer investigating, documenting, stratifying, comparing, validating,
    filtering, or defining an analysis-specific handling strategy over
    fabricating missing scientific data.
12. Do not treat a generated visualization as scientific proof.
13. Do not output code.
14. Do not create evidence objects.
15. Do not repeat the same underlying problem in different wording.
16. Avoid generic phrases such as "analyze your data".
17. Mention concrete detected fields whenever relevant.
18. Unknown columns must be described as unresolved fields whose meaning,
    units, and scientific role should be verified before analytical use.
19. Do not recommend module expansion when the module is already available.
20. Modeling is allowed only when an actual detected target and at least
    two plausible predictors exist.
21. Recommendations should be complementary:
       - prefer no more than ONE recommendation about a single missingness
         issue family;
       - include at least one actionable analysis recommendation when
         a supported analytical opportunity exists;
       - do not spend all recommendation slots on data-quality warnings.
22. Never assume the existence of a recovery source that is not explicitly
    represented in the supplied evidence.
23. Do not mention sampling notes, auxiliary columns, external records,
    external databases, laboratory records, or other recovery sources unless
    that exact source is explicitly present in the supplied evidence.
24. When a missing value cannot be tied to an explicit recovery source,
    recommend investigating, validating, filtering, stratifying, or choosing
    an analysis-specific handling strategy rather than claiming that the
    value can be recovered.
25. A recommendation must answer:
       "What should this researcher do NEXT, and why?"

PRIORITIZATION:

A. Major remaining data-quality risk.
B. Strong multi-field analytical opportunity.
C. Spatial / temporal / species investigations.
D. Important unresolved research variables.
E. Missing-module expansion when genuinely useful.
F. Modeling only when clearly justified.

Return only:
- title
- category
- priority
- reason
- action
- expected_benefit

Optional:
- module
- suggested_model
- target_field

DATASET EVIDENCE:

{evidence_json}
""".strip()


# ============================================================================
# GEMINI RESPONSE NORMALIZATION
# ============================================================================


def _strip_json_code_fence(
    response_text: str,
) -> str:
    """Remove optional Markdown JSON fences."""

    text = str(
        response_text
    ).strip()

    if text.startswith("```json"):

        text = text[
            len("```json"):
        ].strip()

        if text.endswith("```"):
            text = text[:-3].strip()

        return text

    if text.startswith("```"):

        text = text[
            3:
        ].strip()

        if text.endswith("```"):
            text = text[:-3].strip()

    return text


def _clean_ai_payload(
    payload: dict[str, Any],
) -> dict[str, Any]:
    """
    Normalize untrusted AI data.

    Evidence submitted by Gemini is discarded.
    """

    cleaned_root = {
        key: value
        for key, value in payload.items()
        if key in _ALLOWED_AI_ROOT_KEYS
    }

    recommendations = cleaned_root.get(
        "recommendations",
        [],
    )

    if not isinstance(
        recommendations,
        list,
    ):

        cleaned_root[
            "recommendations"
        ] = []

        return cleaned_root

    cleaned_recommendations: list[
        dict[str, Any]
    ] = []

    for item in recommendations:

        if not isinstance(
            item,
            dict,
        ):
            continue

        cleaned_item = {
            key: value
            for key, value in item.items()
            if key in _ALLOWED_AI_RECOMMENDATION_KEYS
        }

        for key in (
            "module",
            "suggested_model",
            "target_field",
        ):

            if cleaned_item.get(key) is None:

                cleaned_item.pop(
                    key,
                    None,
                )

        # AI never owns evidence.
        cleaned_item["evidence"] = []

        cleaned_recommendations.append(
            cleaned_item
        )

    cleaned_root[
        "recommendations"
    ] = cleaned_recommendations

    return cleaned_root


def _parse_gemini_response(
    response: Any,
) -> RecommendationAIResponse:
    """
    Parse Gemini output through the internal Pydantic contract.

    Supports:
        - response.text
        - response.parsed
        - parsed.model_dump()
    """

    errors: list[str] = []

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
                        "Gemini response must be a JSON object."
                    )

                cleaned_payload = _clean_ai_payload(
                    payload
                )

                return RecommendationAIResponse.model_validate(
                    cleaned_payload
                )

            except json.JSONDecodeError as exc:

                errors.append(
                    "Gemini text was not valid JSON: "
                    f"{type(exc).__name__}"
                )

            except Exception as exc:

                errors.append(
                    "Gemini text did not match the recommendation "
                    f"contract: {type(exc).__name__}"
                )

    parsed = getattr(
        response,
        "parsed",
        None,
    )

    if isinstance(
        parsed,
        RecommendationAIResponse,
    ):

        try:

            payload = parsed.model_dump()

            return RecommendationAIResponse.model_validate(
                _clean_ai_payload(
                    payload
                )
            )

        except Exception as exc:

            errors.append(
                "Gemini parsed response could not be normalized: "
                f"{type(exc).__name__}"
            )

    if isinstance(
        parsed,
        dict,
    ):

        try:

            return RecommendationAIResponse.model_validate(
                _clean_ai_payload(
                    parsed
                )
            )

        except Exception as exc:

            errors.append(
                "Gemini structured response could not be normalized: "
                f"{type(exc).__name__}"
            )

    model_dump = getattr(
        parsed,
        "model_dump",
        None,
    )

    if callable(
        model_dump
    ):

        try:

            payload = model_dump()

            if isinstance(
                payload,
                dict,
            ):

                return RecommendationAIResponse.model_validate(
                    _clean_ai_payload(
                        payload
                    )
                )

        except Exception as exc:

            errors.append(
                "Gemini parsed object could not be normalized: "
                f"{type(exc).__name__}"
            )

    raise ValueError(
        "Gemini recommendation response could not be validated: "
        + (
            "; ".join(
                errors[:3]
            )
            if errors
            else
            "no usable recommendation content."
        )
    )


# ============================================================================
# DETERMINISTIC EVIDENCE REBUILD
# ============================================================================


def _sanitize_ai_evidence(
    recommendation: RecommendationItem,
    evidence: dict[str, Any],
) -> list[RecommendationEvidence]:
    """
    Rebuild trusted evidence from deterministic backend facts.

    Any evidence originally supplied by Gemini is ignored.
    """

    text = _combined_recommendation_text(
        recommendation
    )

    deterministic: list[
        RecommendationEvidence
    ] = []

    dataset = evidence["dataset"]
    quality = evidence["quality"]
    compatibility = evidence["compatibility"]
    preprocessing = evidence["preprocessing"]
    visualizations = evidence["visualizations"]

    # ------------------------------------------------------------------------
    # Analysis / modeling evidence.
    # ------------------------------------------------------------------------

    if recommendation.category in {
        "analysis",
        "modeling",
    }:

        deterministic.extend(
            [
                _evidence(
                    metric="final_rows",
                    value=str(
                        dataset["final_rows"]
                    ),
                    source="preprocessing",
                ),
                _evidence(
                    metric="final_columns",
                    value=str(
                        dataset["final_columns"]
                    ),
                    source="preprocessing",
                ),
            ]
        )

    # ------------------------------------------------------------------------
    # Missingness evidence.
    # ------------------------------------------------------------------------

    for item in preprocessing[
        "remaining_missing_values"
    ]:

        column = str(
            item["column"]
        )

        if _field_is_referenced(
            text,
            column,
        ):

            deterministic.append(
                _evidence(
                    metric="remaining_missing_values",
                    value=(
                        f"{item['count']} observations "
                        f"({item['percentage']:.2f}%) in {column}"
                    ),
                    source="preprocessing",
                )
            )

    # ------------------------------------------------------------------------
    # Duplicate evidence.
    # ------------------------------------------------------------------------

    duplicate_count = int(
        preprocessing[
            "duplicate_rows_removed"
        ]
    )

    if (
        duplicate_count > 0
        and (
            "duplicate" in text
            or "repeated" in text
        )
    ):

        original_rows = int(
            dataset["original_rows"]
        )

        ratio = (
            duplicate_count
            / original_rows
            * 100.0
            if original_rows > 0
            else 0.0
        )

        deterministic.extend(
            [
                _evidence(
                    metric="duplicate_rows_removed",
                    value=str(
                        duplicate_count
                    ),
                    source="preprocessing",
                ),
                _evidence(
                    metric="duplicate_row_percentage",
                    value=f"{ratio:.2f}%",
                    source="preprocessing",
                ),
            ]
        )

    # ------------------------------------------------------------------------
    # Schema-review evidence.
    # ------------------------------------------------------------------------

    unknowns = compatibility[
        "important_unknown_columns"
    ]

    if (
        recommendation.category
        == "schema_review"
        and unknowns
    ):

        deterministic.append(
            _evidence(
                metric="important_unknown_columns",
                value=(
                    f"{len(unknowns)} important unrecognized "
                    f"field(s): {', '.join(unknowns[:8])}"
                ),
                source="compatibility",
            )
        )

    # ------------------------------------------------------------------------
    # Module-expansion evidence.
    # ------------------------------------------------------------------------

    if (
        recommendation.category
        == "module_expansion"
    ):

        available_count = len(
            compatibility[
                "available_modules"
            ]
        )

        total_count = len(
            constants.ALL_AQUALINK_MODULES
        )

        deterministic.append(
            _evidence(
                metric="module_coverage",
                value=(
                    f"{compatibility['module_coverage'] * 100:.0f}% "
                    f"({available_count}/{total_count})"
                ),
                source="compatibility",
            )
        )

        if compatibility[
            "missing_modules"
        ]:

            deterministic.append(
                _evidence(
                    metric="unavailable_modules",
                    value=", ".join(
                        compatibility[
                            "missing_modules"
                        ]
                    ),
                    source="compatibility",
                )
            )

    # ------------------------------------------------------------------------
    # Target field evidence.
    # ------------------------------------------------------------------------

    if recommendation.target_field:

        target = recommendation.target_field

        if target in compatibility[
            "detected_fields"
        ]:

            deterministic.append(
                _evidence(
                    metric="detected_target_field",
                    value=target,
                    source="compatibility",
                )
            )

    # ------------------------------------------------------------------------
    # Visualization evidence.
    # ------------------------------------------------------------------------

    if (
        visualizations["count"] > 0
        and (
            "visualization" in text
            or "plot" in text
            or "sampling location" in text
            or "species" in text
        )
    ):

        for visualization in visualizations.get(
            "plot_types",
            [],
        ):

            normalized_visualization = _normalize_text(
                visualization
            )

            readable_visualization = (
                normalized_visualization.replace(
                    "_",
                    " ",
                )
            )

            if (
                normalized_visualization in text
                or readable_visualization in text
            ):

                deterministic.append(
                    _evidence(
                        metric="generated_visualization",
                        value=visualization,
                        source="visualization",
                    )
                )

    # ------------------------------------------------------------------------
    # Quality evidence.
    # ------------------------------------------------------------------------

    if recommendation.category == "data_quality":

        deterministic.append(
            _evidence(
                metric="quality_score",
                value=str(
                    quality["score"]
                ),
                source="summary",
            )
        )

    # ------------------------------------------------------------------------
    # Absolute evidence safety fallback.
    # ------------------------------------------------------------------------

    if not deterministic:

        deterministic.append(
            _evidence(
                metric="final_rows",
                value=str(
                    dataset["final_rows"]
                ),
                source="preprocessing",
            )
        )

    return _deduplicate_evidence(
        deterministic
    )


# ============================================================================
# PRIORITY NORMALIZATION
# ============================================================================


def _normalize_recommendation_priority(
    recommendation: RecommendationItem,
    evidence: dict[str, Any],
) -> str:
    """
    Deterministically normalize recommendation priority.

    Gemini cannot arbitrarily classify everything as high.
    """

    category = recommendation.category
    text = _combined_recommendation_text(
        recommendation
    )

    if category == "modeling":
        return "low"

    if category == "analysis":

        detected = set(
            evidence[
                "compatibility"
            ]["detected_fields"]
        )

        if (
            {
                "water_temperature_celsius",
                "salinity_ppt",
                "depth_meters",
            }
            <= detected
            and
            "temperature" in text
            and
            "salinity" in text
            and
            "depth" in text
        ):

            return "high"

        return "medium"

    if category == "module_expansion":

        missing_modules = evidence[
            "compatibility"
        ]["missing_modules"]

        if not missing_modules:
            return "low"

        if not evidence[
            "compatibility"
        ]["available_modules"]:

            return "high"

        return "medium"

    if category == "schema_review":

        important_unknowns = evidence[
            "compatibility"
        ]["important_unknown_columns"]

        if len(
            important_unknowns
        ) >= 3:

            return "high"

        if important_unknowns:
            return "medium"

        return "low"

    if category == "data_quality":

        missing_items = evidence[
            "preprocessing"
        ]["remaining_missing_values"]

        referenced_metric = None

        for item in missing_items:

            if _field_is_referenced(
                text,
                str(
                    item["column"]
                ),
            ):

                referenced_metric = item
                break

        if referenced_metric is None and missing_items:
            referenced_metric = missing_items[0]

        if referenced_metric:

            percentage = float(
                referenced_metric["percentage"]
            )

            if percentage >= _MISSING_HIGH_THRESHOLD:
                return "high"

            if percentage >= _MISSING_MEDIUM_THRESHOLD:
                return "medium"

        duplicate_count = int(
            evidence[
                "preprocessing"
            ]["duplicate_rows_removed"]
        )

        if duplicate_count > 0:

            original_rows = int(
                evidence[
                    "dataset"
                ]["original_rows"]
            )

            ratio = (
                duplicate_count
                / original_rows
                * 100.0
                if original_rows > 0
                else 0.0
            )

            if ratio >= _DUPLICATE_HIGH_THRESHOLD:
                return "high"

            if ratio >= _DUPLICATE_MEDIUM_THRESHOLD:
                return "medium"

        return "low"

    return "low"


# ============================================================================
# SEMANTIC RECOMMENDATION CLASSIFICATION
# ============================================================================


def _recommendation_topic(
    recommendation: RecommendationItem,
) -> str:
    """
    Determine the recommendation's underlying research topic.

    Used exclusively for deterministic semantic deduplication.
    """

    text = _combined_recommendation_text(
        recommendation
    )

    # ------------------------------------------------------------------------
    # Specific missingness topics.
    # ------------------------------------------------------------------------

    if (
        recommendation.category == "data_quality"
        and (
            "missing" in text
            or "missingness" in text
            or "incomplete" in text
        )
    ):

        missing_terms = (
            "subregions",
            "location_name",
            "cphl",
            "nitrate",
            "oxygen",
            "dissolved oxygen",
            "ph",
            "abundance",
            "edna",
            "measurement",
            "keywords",
            "unit",
            "species_name",
            "sampling_method",
        )

        for token in missing_terms:

            if token in text:
                return (
                    f"missingness:{token}"
                )

        return "missingness:dataset"

    if (
        recommendation.category == "data_quality"
        and (
            "duplicate" in text
            or "repeated record" in text
        )
    ):

        return "duplicate_records"

    if recommendation.category == "schema_review":
        return "schema_review"

    if recommendation.category == "module_expansion":

        for module in constants.ALL_AQUALINK_MODULES:

            display_name = (
                constants.MODULE_DISPLAY_NAMES.get(
                    module,
                    module,
                )
            )

            if (
                _normalize_text(module) in text
                or _normalize_text(display_name) in text
            ):

                return (
                    f"module_expansion:{module}"
                )

        return "module_expansion"

    # ------------------------------------------------------------------------
    # Analysis topics.
    # ------------------------------------------------------------------------

    if (
        recommendation.category == "analysis"
        and (
            (
                "temperature" in text
                and "salinity" in text
                and "depth" in text
            )
            or "oceanographic profile" in text
        )
    ):

        return (
            "oceanographic_temperature_salinity_depth"
        )

    if (
        recommendation.category == "analysis"
        and (
            "sampling location" in text
            or "geographic sampling" in text
            or (
                "latitude" in text
                and "longitude" in text
            )
        )
    ):

        return "spatial_sampling"

    if (
        recommendation.category == "analysis"
        and (
            "species" in text
            or "biodiversity" in text
            or "richness" in text
        )
    ):

        return "species_analysis"

    if (
        recommendation.category == "analysis"
        and (
            "observation date" in text
            or "temporal coverage" in text
            or "over time" in text
            or "date distribution" in text
        )
    ):

        return "temporal_analysis"

    if recommendation.category == "modeling":
        return "modeling"

    return (
        f"{recommendation.category}:"
        f"{_normalize_text(recommendation.title)}"
    )


def _recommendation_signature(
    recommendation: RecommendationItem,
) -> tuple[str, str]:
    """Return deterministic semantic signature."""

    return (
        recommendation.category,
        _recommendation_topic(
            recommendation
        ),
    )


# ============================================================================
# CATEGORY DIVERSITY
# ============================================================================


def _category_limit(
    category: str,
) -> int:
    """Return maximum number of recommendations allowed for a category."""

    return {
        "data_quality": _MAX_DATA_QUALITY_RECOMMENDATIONS,
        "schema_review": _MAX_SCHEMA_REVIEW_RECOMMENDATIONS,
        "module_expansion": _MAX_MODULE_EXPANSION_RECOMMENDATIONS,
        "analysis": _MAX_ANALYSIS_RECOMMENDATIONS,
        "modeling": _MAX_MODELING_RECOMMENDATIONS,
    }.get(
        category,
        1,
    )


# ============================================================================
# SINGLE AI RECOMMENDATION VALIDATION
# ============================================================================


def _validate_single_recommendation(
    recommendation: RecommendationItem,
    compatibility_result: CompatibilityResult,
    evidence: dict[str, Any],
) -> RecommendationItem | None:
    """Validate one AI recommendation against deterministic facts."""

    title = _safe_text(
        recommendation.title,
        _MAX_AI_RECOMMENDATION_TEXT,
    )

    reason = _safe_text(
        recommendation.reason,
        _MAX_AI_REASONING_LENGTH,
    )

    action = _safe_text(
        recommendation.action,
        _MAX_AI_REASONING_LENGTH,
    )

    expected_benefit = _safe_text(
        recommendation.expected_benefit,
        _MAX_AI_REASONING_LENGTH,
    )

    if (
        len(title) < 8
        or len(reason) < 20
        or len(action) < 20
        or len(expected_benefit) < 15
    ):

        return None

    if recommendation.category not in _ALLOWED_CATEGORIES:
        return None

    if recommendation.priority not in _ALLOWED_PRIORITIES:
        return None

    combined_text = " ".join(
        [
            title,
            reason,
            action,
            expected_benefit,
        ]
    )

    normalized_text = _normalize_text(
        combined_text
    )

    # ------------------------------------------------------------------------
    # Scientific safety.
    # ------------------------------------------------------------------------

    if _contains_any_phrase(
        normalized_text,
        _UNSAFE_CLAIM_PHRASES,
    ):
        return None

    # ------------------------------------------------------------------------
    # Unsupported recovery-source safety.
    #
    # This prevents Gemini from inventing external or auxiliary recovery
    # sources that are not present in deterministic evidence.
    # ------------------------------------------------------------------------

    if _contains_any_phrase(
        normalized_text,
        _UNSUPPORTED_RECOVERY_PHRASES,
    ):
        return None

    # ------------------------------------------------------------------------
    # Generic recommendation filter.
    # ------------------------------------------------------------------------

    if _contains_any_phrase(
        normalized_text,
        _GENERIC_PHRASES,
    ):

        concrete_reference = False

        for field in _detected_fields(
            compatibility_result
        ):

            if _field_is_referenced(
                normalized_text,
                field,
            ):

                concrete_reference = True
                break

        if not concrete_reference:

            for unknown in evidence[
                "compatibility"
            ]["important_unknown_columns"]:

                unknown_text = _normalize_text(
                    unknown
                )

                if (
                    unknown_text in normalized_text
                    or unknown_text.replace(
                        "_",
                        " ",
                    ) in normalized_text
                ):

                    concrete_reference = True
                    break

        if not concrete_reference:
            return None

    # ------------------------------------------------------------------------
    # Module validation.
    # ------------------------------------------------------------------------

    available_modules = _available_modules(
        compatibility_result
    )

    module = (
        recommendation.module.strip().lower()
        if recommendation.module
        else None
    )

    if module is not None:

        if module not in set(
            constants.ALL_AQUALINK_MODULES
        ):
            return None

        if module not in available_modules:
            return None

    # ------------------------------------------------------------------------
    # Module-expansion validation.
    # ------------------------------------------------------------------------

    if recommendation.category == "module_expansion":

        missing_modules = set(
            compatibility_result.missing_modules
        )

        if not missing_modules:
            return None

        mentioned_missing_module = False

        for missing_module in missing_modules:

            display_name = (
                constants.MODULE_DISPLAY_NAMES.get(
                    missing_module,
                    missing_module,
                )
            )

            if (
                _normalize_text(
                    missing_module
                ) in normalized_text
                or _normalize_text(
                    display_name
                ) in normalized_text
            ):

                mentioned_missing_module = True
                break

        if not mentioned_missing_module:
            return None

        expansion_terms = (
            "add",
            "include",
            "map",
            "extend",
            "schema",
            "field",
            "requirement",
            "provide",
            "detect",
        )

        if not any(
            term in normalized_text
            for term in expansion_terms
        ):
            return None

    # ------------------------------------------------------------------------
    # Target-field validation.
    # ------------------------------------------------------------------------

    detected_fields = _detected_fields(
        compatibility_result
    )

    allowed_fields = set(
        constants.ALL_CANONICAL_COLUMNS
    )

    target_field = (
        recommendation.target_field.strip().lower()
        if recommendation.target_field
        else None
    )

    if target_field is not None:

        if target_field not in allowed_fields:
            return None

        if target_field not in detected_fields:
            return None

        if not _field_is_referenced(
            normalized_text,
            target_field,
        ):
            return None

    # ------------------------------------------------------------------------
    # Modeling validation.
    # ------------------------------------------------------------------------

    suggested_model = (
        recommendation.suggested_model.strip()
        if recommendation.suggested_model
        else None
    )

    if recommendation.category == "modeling":

        if not target_field:
            return None

        if not suggested_model:
            return None

        final_rows = int(
            evidence[
                "dataset"
            ]["final_rows"]
        )

        if final_rows < _MIN_MODELING_ROWS:
            return None

        predictors = [
            field
            for field in (
                "depth_meters",
                "salinity_ppt",
                "latitude",
                "longitude",
            )
            if field in detected_fields
            and field != target_field
        ]

        if len(
            predictors
        ) < _MIN_MODEL_PREDICTORS:

            return None

        modeling_terms = (
            "evaluate",
            "validate",
            "baseline",
            "prediction",
            "predict",
            "regression",
            "model",
            "holdout",
            "cross validation",
            "cross-validation",
        )

        if not any(
            term in normalized_text
            for term in modeling_terms
        ):
            return None

    else:

        target_field = None
        suggested_model = None

    # ------------------------------------------------------------------------
    # Dataset-specificity validation.
    # ------------------------------------------------------------------------

    specific_reference_found = False

    for field in detected_fields:

        if _field_is_referenced(
            normalized_text,
            field,
        ):

            specific_reference_found = True
            break

    if not specific_reference_found:

        for unknown in evidence[
            "compatibility"
        ]["important_unknown_columns"]:

            unknown_normalized = _normalize_text(
                unknown
            )

            readable_unknown = (
                unknown_normalized.replace(
                    "_",
                    " ",
                )
            )

            if (
                unknown_normalized in normalized_text
                or readable_unknown in normalized_text
            ):

                specific_reference_found = True
                break

    if not specific_reference_found:

        if recommendation.category == "data_quality":

            specific_reference_found = any(
                phrase in normalized_text
                for phrase in (
                    "missing",
                    "missingness",
                    "duplicate",
                    "repeated",
                )
            )

        elif recommendation.category == "module_expansion":

            specific_reference_found = bool(
                compatibility_result.missing_modules
            )

        elif recommendation.category == "schema_review":

            specific_reference_found = bool(
                evidence[
                    "compatibility"
                ]["important_unknown_columns"]
            )

    if not specific_reference_found:
        return None

    # ------------------------------------------------------------------------
    # Deterministically rebuild evidence.
    # ------------------------------------------------------------------------

    normalized_recommendation = RecommendationItem(
        title=title,
        category=recommendation.category,
        priority=recommendation.priority,
        reason=reason,
        action=action,
        evidence=[],
        expected_benefit=expected_benefit,
        module=module,
        suggested_model=suggested_model,
        target_field=target_field,
    )

    safe_evidence = _sanitize_ai_evidence(
        recommendation=normalized_recommendation,
        evidence=evidence,
    )

    # ------------------------------------------------------------------------
    # Deterministically normalize priority.
    # ------------------------------------------------------------------------

    priority = _normalize_recommendation_priority(
        recommendation=normalized_recommendation,
        evidence=evidence,
    )

    return RecommendationItem(
        title=title,
        category=recommendation.category,
        priority=priority,
        reason=reason,
        action=action,
        evidence=safe_evidence,
        expected_benefit=expected_benefit,
        module=module,
        suggested_model=suggested_model,
        target_field=target_field,
    )


def _validate_recommendations(
    ai_response: RecommendationAIResponse,
    compatibility_result: CompatibilityResult,
    evidence: dict[str, Any],
) -> list[RecommendationItem]:
    """Validate all AI recommendations independently."""

    _, maximum = (
        _get_recommendation_count_range()
    )

    validated: list[
        RecommendationItem
    ] = []

    seen_signatures: set[
        tuple[str, str]
    ] = set()

    category_counts: dict[str, int] = {}

    for recommendation in (
        ai_response.recommendations
    ):

        safe = _validate_single_recommendation(
            recommendation=recommendation,
            compatibility_result=compatibility_result,
            evidence=evidence,
        )

        if safe is None:
            continue

        signature = _recommendation_signature(
            safe
        )

        if signature in seen_signatures:
            continue

        category = safe.category

        if (
            category_counts.get(
                category,
                0,
            )
            >= _category_limit(
                category
            )
        ):
            continue

        seen_signatures.add(
            signature
        )

        category_counts[
            category
        ] = (
            category_counts.get(
                category,
                0,
            )
            + 1
        )

        validated.append(
            safe
        )

        if len(
            validated
        ) >= maximum:

            break

    # High-value items first.
    validated.sort(
        key=lambda item: (
            -_priority_rank(
                item.priority
            ),
            -len(
                item.evidence
            ),
        )
    )

    return validated


# ============================================================================
# RECOMMENDATION MERGING / DIVERSITY SELECTION
# ============================================================================


def _append_unique(
    recommendations: list[RecommendationItem],
    recommendation: RecommendationItem,
) -> None:
    """Append only when semantic topic is unique."""

    signature = _recommendation_signature(
        recommendation
    )

    if any(
        signature
        == _recommendation_signature(
            existing
        )
        for existing in recommendations
    ):

        return

    recommendations.append(
        recommendation
    )


def _candidate_sort_key(
    recommendation: RecommendationItem,
) -> tuple[int, int]:
    """
    Deterministic quality key.

    Priority dominates.
    Evidence count is secondary.
    """

    return (
        _priority_rank(
            recommendation.priority
        ),
        len(
            recommendation.evidence
        ),
    )


def _select_diverse_recommendations(
    ai_recommendations: list[RecommendationItem],
    fallback_recommendations: list[RecommendationItem],
) -> list[RecommendationItem]:
    """
    Select the final recommendation set with semantic and category diversity.

    Strategy
    --------

    1. Deduplicate AI and fallback candidates semantically.
    2. Prefer high-priority recommendations.
    3. Never allow one category to dominate the final list.
    4. Prefer complementary analytical opportunities.
    5. Use deterministic fallbacks whenever AI leaves a gap.
    """

    _, maximum = (
        _get_recommendation_count_range()
    )

    pool: list[
        RecommendationItem
    ] = []

    for recommendation in (
        ai_recommendations
    ):

        _append_unique(
            pool,
            recommendation,
        )

    for recommendation in (
        fallback_recommendations
    ):

        _append_unique(
            pool,
            recommendation,
        )

    pool.sort(
        key=lambda item: (
            -_candidate_sort_key(
                item
            )[0],
            -_candidate_sort_key(
                item
            )[1],
        )
    )

    selected: list[
        RecommendationItem
    ] = []

    category_counts: dict[str, int] = {}

    for candidate in pool:

        category = candidate.category

        current_count = category_counts.get(
            category,
            0,
        )

        if (
            current_count
            >= _category_limit(
                category
            )
        ):
            continue

        if any(
            _recommendation_signature(
                candidate
            )
            == _recommendation_signature(
                existing
            )
            for existing in selected
        ):
            continue

        selected.append(
            candidate
        )

        category_counts[
            category
        ] = current_count + 1

        if len(
            selected
        ) >= maximum:

            break

    if len(
        selected
    ) < maximum:

        for candidate in pool:

            if any(
                _recommendation_signature(
                    candidate
                )
                == _recommendation_signature(
                    existing
                )
                for existing in selected
            ):
                continue

            category = candidate.category

            if (
                category_counts.get(
                    category,
                    0,
                )
                >= _category_limit(
                    category
                )
            ):
                continue

            selected.append(
                candidate
            )

            category_counts[
                category
            ] = (
                category_counts.get(
                    category,
                    0,
                )
                + 1
            )

            if len(
                selected
            ) >= maximum:

                break

    return selected[
        :maximum
    ]


def _merge_ai_with_fallback(
    ai_recommendations: list[RecommendationItem],
    fallback_recommendations: list[RecommendationItem],
) -> list[RecommendationItem]:
    """
    Merge AI and deterministic recommendations using diversity-aware
    selection.

    AI wording is preferred where it provides a unique validated topic.
    Deterministic fallbacks fill gaps.
    """

    return _select_diverse_recommendations(
        ai_recommendations=ai_recommendations,
        fallback_recommendations=fallback_recommendations,
    )


# ============================================================================
# DETERMINISTIC FALLBACK BUILDERS
# ============================================================================


def _build_missing_values_recommendation(
    validation_result: DatasetValidationResult,
    preprocessing_result: PreprocessingResult,
    summary_result: SummaryResult,
) -> RecommendationItem | None:
    """
    Build one recommendation around the strongest remaining missingness.

    Blind imputation is never recommended.
    """

    top_missing = _top_remaining_missing(
        validation_result=validation_result,
        preprocessing_result=preprocessing_result,
    )

    if not top_missing:
        return None

    column = str(
        top_missing["column"]
    )

    count = int(
        top_missing["count"]
    )

    percentage = float(
        top_missing["percentage"]
    )

    if percentage >= _MISSING_HIGH_THRESHOLD:

        priority = "high"

    elif percentage >= _MISSING_MEDIUM_THRESHOLD:

        priority = "medium"

    else:

        priority = "low"

    return RecommendationItem(
        title=(
            f"Investigate missingness in {column}"
        ),
        category="data_quality",
        priority=priority,
        reason=(
            f"The processed dataset still contains {count} missing "
            f"observation(s) ({percentage:.2f}%) in '{column}'."
        ),
        action=(
            f"Examine why '{column}' is missing, determine whether the "
            "missing records are systematic, and choose an analysis-specific "
            "handling strategy rather than automatically filling values."
        ),
        evidence=[
            _evidence(
                metric="remaining_missing_values",
                value=(
                    f"{count} observations "
                    f"({percentage:.2f}%) in {column}"
                ),
                source="preprocessing",
            ),
            _evidence(
                metric="quality_score",
                value=str(
                    summary_result.dataset_overview.quality_score
                ),
                source="summary",
            ),
        ],
        expected_benefit=(
            "Makes downstream analyses more transparent and prevents "
            "unsupported assumptions about incomplete observations."
        ),
    )


def _build_duplicate_recommendation(
    preprocessing_result: PreprocessingResult,
) -> RecommendationItem | None:
    """Build a duplicate-record recommendation when duplicates were removed."""

    duplicate_count = int(
        preprocessing_result.duplicate_rows_removed
    )

    if duplicate_count <= 0:
        return None

    original_rows = int(
        preprocessing_result.rows_before
    )

    ratio = (
        duplicate_count
        / original_rows
        * 100.0
        if original_rows > 0
        else 0.0
    )

    if ratio >= _DUPLICATE_HIGH_THRESHOLD:

        priority = "high"

    elif ratio >= _DUPLICATE_MEDIUM_THRESHOLD:

        priority = "medium"

    else:

        priority = "low"

    return RecommendationItem(
        title="Review the source of duplicate records",
        category="data_quality",
        priority=priority,
        reason=(
            f"The preprocessing stage removed {duplicate_count} duplicate "
            "row(s), so repeated records were present in the uploaded dataset."
        ),
        action=(
            "Confirm that the removed rows were true duplicates rather than "
            "legitimate repeated measurements, and review the collection, "
            "merge, or export process that produced them."
        ),
        evidence=[
            _evidence(
                metric="duplicate_rows_removed",
                value=str(
                    duplicate_count
                ),
                source="preprocessing",
            ),
            _evidence(
                metric="duplicate_row_percentage",
                value=f"{ratio:.2f}%",
                source="preprocessing",
            ),
        ],
        expected_benefit=(
            "Reduces the risk that repeated records distort frequencies, "
            "statistics, or downstream analysis."
        ),
    )


def _build_unknown_columns_recommendation(
    compatibility_result: CompatibilityResult,
) -> RecommendationItem | None:
    """Build a schema-review recommendation for unresolved fields."""

    important_unknowns = _important_unknown_columns(
        compatibility_result
    )

    if not important_unknowns:
        return None

    examples = ", ".join(
        important_unknowns[:6]
    )

    priority = (
        "high"
        if len(
            important_unknowns
        ) >= 3
        else "medium"
    )

    return RecommendationItem(
        title="Review important unrecognized research fields",
        category="schema_review",
        priority=priority,
        reason=(
            f"{len(important_unknowns)} potentially useful field(s) remain "
            "outside the AquaLink canonical schema, including "
            f"{examples}."
        ),
        action=(
            "Verify the scientific meaning, units, and collection context "
            "of these fields. Map them only when the meaning is unambiguous; "
            "otherwise retain them as documented custom research variables."
        ),
        evidence=[
            _evidence(
                metric="important_unknown_columns",
                value=(
                    f"{len(important_unknowns)} field(s): "
                    f"{', '.join(important_unknowns[:8])}"
                ),
                source="compatibility",
            ),
        ],
        expected_benefit=(
            "Prevents useful variables from being overlooked while avoiding "
            "unsafe automatic schema mappings."
        ),
    )


def _build_missing_module_recommendations(
    compatibility_result: CompatibilityResult,
) -> list[RecommendationItem]:
    """Build recommendations only for genuinely unavailable modules."""

    recommendations: list[
        RecommendationItem
    ] = []

    for missing_module in (
        compatibility_result.missing_modules
    ):

        module_name = (
            constants.MODULE_DISPLAY_NAMES.get(
                missing_module,
                missing_module,
            )
        )

        required_all = list(
            constants.MODULE_REQUIRED_ALL.get(
                missing_module,
                (),
            )
        )

        required_any = list(
            constants.MODULE_REQUIRED_ANY.get(
                missing_module,
                (),
            )
        )

        required_fields = list(
            dict.fromkeys(
                [
                    *required_all,
                    *required_any,
                ]
            )
        )

        requirements_text = (
            ", ".join(
                required_fields
            )
            if required_fields
            else "the module's required schema fields"
        )

        recommendations.append(
            RecommendationItem(
                title=(
                    f"Expand the schema for {module_name}"
                ),
                category="module_expansion",
                priority="medium",
                reason=(
                    f"The {module_name} module is unavailable because "
                    "its required schema information was not detected."
                ),
                action=(
                    "Only if this research path is genuinely needed, verify "
                    "the source data and then include or correctly map "
                    f"the relevant field(s): {requirements_text}."
                ),
                evidence=[
                    _evidence(
                        metric="module_coverage",
                        value=(
                            f"{compatibility_result.compatibility_score * 100:.0f}%"
                        ),
                        source="compatibility",
                    ),
                    _evidence(
                        metric="unavailable_module",
                        value=module_name,
                        source="compatibility",
                    ),
                ],
                expected_benefit=(
                    f"Enables the {module_name} analysis path when the "
                    "corresponding research data genuinely exists."
                ),
            )
        )

    return recommendations


# ============================================================================
# DETERMINISTIC ANALYTICAL RECOMMENDATIONS
# ============================================================================


def _build_oceanographic_recommendation(
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
    visualization_result: VisualizationResult,
) -> RecommendationItem | None:
    """Build the strongest supported oceanographic analysis."""

    if (
        constants.MODULE_OCEANOGRAPHIC
        not in _available_modules(
            compatibility_result
        )
    ):
        return None

    detected = _detected_fields(
        compatibility_result
    )

    if {
        "water_temperature_celsius",
        "salinity_ppt",
        "depth_meters",
    } <= detected:

        relationship_plot = any(
            visualization.plot_type
            in {
                "temperature_salinity_relationship",
                "temperature_depth",
                "salinity_depth",
            }
            for visualization in (
                visualization_result.visualizations
            )
        )

        evidence = [
            _evidence(
                metric="detected_fields",
                value=(
                    "depth_meters, "
                    "water_temperature_celsius, "
                    "salinity_ppt"
                ),
                source="compatibility",
            ),
            _evidence(
                metric="final_rows",
                value=str(
                    preprocessing_result.rows_after
                ),
                source="preprocessing",
            ),
        ]

        if relationship_plot:

            evidence.append(
                _evidence(
                    metric="generated_visualizations",
                    value=(
                        "Oceanographic relationship visualization available"
                    ),
                    source="visualization",
                )
            )

        return RecommendationItem(
            title=(
                "Investigate temperature and salinity variation across depth"
            ),
            category="analysis",
            priority="high",
            reason=(
                "The processed dataset contains water temperature, salinity, "
                "and depth, providing a strong basis for a focused "
                "oceanographic profile investigation."
            ),
            action=(
                "Compare temperature and salinity across meaningful depth "
                "intervals and use the observed patterns to define a focused "
                "oceanographic research question."
            ),
            evidence=_deduplicate_evidence(
                evidence
            ),
            expected_benefit=(
                "Provides a focused multivariable analysis path using fields "
                "already supported by AquaLink."
            ),
            module=constants.MODULE_OCEANOGRAPHIC,
        )

    if {
        "depth_meters",
        "water_temperature_celsius",
    } <= detected:

        return RecommendationItem(
            title="Investigate water-temperature variation by depth",
            category="analysis",
            priority="medium",
            reason=(
                "Depth and water temperature are both detected and can be "
                "examined together through the Oceanographic module."
            ),
            action=(
                "Group observations into meaningful depth intervals and "
                "compare temperature distributions before deciding whether "
                "a more detailed profile analysis is warranted."
            ),
            evidence=[
                _evidence(
                    metric="detected_fields",
                    value=(
                        "depth_meters, "
                        "water_temperature_celsius"
                    ),
                    source="compatibility",
                ),
                _evidence(
                    metric="final_rows",
                    value=str(
                        preprocessing_result.rows_after
                    ),
                    source="preprocessing",
                ),
            ],
            expected_benefit=(
                "Provides a focused environmental analysis instead of only "
                "a univariate temperature summary."
            ),
            module=constants.MODULE_OCEANOGRAPHIC,
        )

    if {
        "depth_meters",
        "salinity_ppt",
    } <= detected:

        return RecommendationItem(
            title="Investigate salinity variation by depth",
            category="analysis",
            priority="medium",
            reason=(
                "Depth and salinity are both detected and can be examined "
                "together using the Oceanographic module."
            ),
            action=(
                "Compare salinity across meaningful depth intervals and "
                "inspect whether the distribution changes enough to justify "
                "a deeper oceanographic investigation."
            ),
            evidence=[
                _evidence(
                    metric="detected_fields",
                    value=(
                        "depth_meters, salinity_ppt"
                    ),
                    source="compatibility",
                ),
                _evidence(
                    metric="final_rows",
                    value=str(
                        preprocessing_result.rows_after
                    ),
                    source="preprocessing",
                ),
            ],
            expected_benefit=(
                "Creates a targeted environmental analysis based on fields "
                "already supported by AquaLink."
            ),
            module=constants.MODULE_OCEANOGRAPHIC,
        )

    return None


def _build_spatial_recommendation(
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
    visualization_result: VisualizationResult,
) -> RecommendationItem | None:
    """Build a spatial-sampling recommendation when supported."""

    if (
        constants.MODULE_SPATIAL_MAPPING
        not in _available_modules(
            compatibility_result
        )
    ):
        return None

    detected = _detected_fields(
        compatibility_result
    )

    if not {
        "latitude",
        "longitude",
    } <= detected:
        return None

    spatial_plot = any(
        visualization.plot_type
        == "sampling_locations"
        for visualization in (
            visualization_result.visualizations
        )
    )

    evidence = [
        _evidence(
            metric="spatial_fields",
            value="latitude, longitude",
            source="compatibility",
        ),
        _evidence(
            metric="final_rows",
            value=str(
                preprocessing_result.rows_after
            ),
            source="preprocessing",
        ),
    ]

    if spatial_plot:

        evidence.append(
            _evidence(
                metric="sampling_location_plot",
                value="generated successfully",
                source="visualization",
            )
        )

    return RecommendationItem(
        title="Assess geographic sampling coverage",
        category="analysis",
        priority="medium",
        reason=(
            "Latitude and longitude are available, so the geographic "
            "distribution of observations can be assessed directly."
        ),
        action=(
            "Inspect the sampling-location visualization for concentrated "
            "regions, sparse areas, and possible coverage gaps before making "
            "spatial comparisons."
        ),
        evidence=_deduplicate_evidence(
            evidence
        ),
        expected_benefit=(
            "Helps determine whether the sampling design is broad, "
            "concentrated, or potentially uneven."
        ),
        module=constants.MODULE_SPATIAL_MAPPING,
    )


def _build_species_recommendation(
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
    visualization_result: VisualizationResult,
) -> RecommendationItem | None:
    """Build a species-focused recommendation when supported."""

    if (
        constants.MODULE_SPECIES_IDENTIFICATION
        not in _available_modules(
            compatibility_result
        )
    ):
        return None

    if not _field_is_detected(
        compatibility_result,
        "species_name",
    ):
        return None

    species_plot = any(
        visualization.plot_type
        in {
            "top_species_frequency",
            "species_richness_over_time",
            "species_spatial_distribution",
        }
        for visualization in (
            visualization_result.visualizations
        )
    )

    evidence = [
        _evidence(
            metric="species_field",
            value="species_name",
            source="compatibility",
        ),
        _evidence(
            metric="final_rows",
            value=str(
                preprocessing_result.rows_after
            ),
            source="preprocessing",
        ),
    ]

    if species_plot:

        evidence.append(
            _evidence(
                metric="species_visualization",
                value="generated successfully",
                source="visualization",
            )
        )

    return RecommendationItem(
        title="Assess observed species composition and richness",
        category="analysis",
        priority="medium",
        reason=(
            "A recognized species field is available and the Species "
            "Identification module can support biodiversity-oriented "
            "exploration."
        ),
        action=(
            "Review frequently recorded species and, where spatial or "
            "temporal context is available, compare observed richness "
            "across sampling conditions."
        ),
        evidence=_deduplicate_evidence(
            evidence
        ),
        expected_benefit=(
            "Provides a focused biodiversity-analysis starting point "
            "before more advanced community methods."
        ),
        module=constants.MODULE_SPECIES_IDENTIFICATION,
    )


def _build_modeling_recommendation(
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
) -> RecommendationItem | None:
    """
    Build a conservative modeling recommendation.

    Modeling is never used merely as filler.
    """

    final_rows = int(
        preprocessing_result.rows_after
    )

    if final_rows < _MIN_MODELING_ROWS:
        return None

    if (
        constants.MODULE_OCEANOGRAPHIC
        not in _available_modules(
            compatibility_result
        )
    ):
        return None

    detected = _detected_fields(
        compatibility_result
    )

    target = "water_temperature_celsius"

    predictors = [
        field
        for field in (
            "depth_meters",
            "salinity_ppt",
            "latitude",
            "longitude",
        )
        if field in detected
        and field != target
    ]

    if (
        target not in detected
        or len(
            predictors
        ) < _MIN_MODEL_PREDICTORS
    ):
        return None

    return RecommendationItem(
        title="Evaluate a water-temperature prediction baseline",
        category="modeling",
        priority="low",
        reason=(
            "Water temperature is a detected continuous field and multiple "
            "measurable predictors are available for a supervised regression "
            "baseline."
        ),
        action=(
            "Evaluate water temperature using held-out validation, compare "
            "a simple baseline with a tree-based regression candidate, and "
            "retain the approach only if the validation performance and "
            "scientific interpretation are useful."
        ),
        evidence=[
            _evidence(
                metric="target_field",
                value=target,
                source="compatibility",
            ),
            _evidence(
                metric="candidate_predictors",
                value=", ".join(
                    predictors
                ),
                source="compatibility",
            ),
            _evidence(
                metric="final_rows",
                value=str(
                    final_rows
                ),
                source="preprocessing",
            ),
        ],
        expected_benefit=(
            "Provides a defensible baseline for testing whether the available "
            "environmental and spatial variables contain useful predictive "
            "signal for water temperature."
        ),
        module=constants.MODULE_OCEANOGRAPHIC,
        suggested_model="Random Forest Regression",
        target_field=target,
    )


def _build_temporal_recommendation(
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
) -> RecommendationItem | None:
    """Build temporal-coverage recommendation when a date exists."""

    if not _field_is_detected(
        compatibility_result,
        "observation_date",
    ):
        return None

    return RecommendationItem(
        title="Examine observation coverage over time",
        category="analysis",
        priority="low",
        reason=(
            "An observation-date field is available, allowing the temporal "
            "coverage of sampling records to be reviewed."
        ),
        action=(
            "Inspect the distribution of observations across dates and "
            "identify unusually dense or sparse periods before interpreting "
            "temporal differences."
        ),
        evidence=[
            _evidence(
                metric="observation_date",
                value="detected",
                source="compatibility",
            ),
            _evidence(
                metric="final_rows",
                value=str(
                    preprocessing_result.rows_after
                ),
                source="preprocessing",
            ),
        ],
        expected_benefit=(
            "Helps distinguish broad temporal coverage from isolated or "
            "uneven sampling periods."
        ),
    )


# ============================================================================
# DETERMINISTIC FALLBACK RANKING
# ============================================================================


def _fallback_recommendations(
    validation_result: DatasetValidationResult,
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
    summary_result: SummaryResult,
    visualization_result: VisualizationResult,
) -> list[RecommendationItem]:
    """
    Build deterministic recommendations in research-priority order.

    The fallback pool intentionally contains more candidates than the final
    response. Diversity-aware selection happens afterward.
    """

    candidates: list[
        RecommendationItem
    ] = []

    missing = _build_missing_values_recommendation(
        validation_result=validation_result,
        preprocessing_result=preprocessing_result,
        summary_result=summary_result,
    )

    if missing:
        candidates.append(
            missing
        )

    duplicate = _build_duplicate_recommendation(
        preprocessing_result
    )

    if duplicate:
        candidates.append(
            duplicate
        )

    oceanographic = _build_oceanographic_recommendation(
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
        visualization_result=visualization_result,
    )

    if oceanographic:
        candidates.append(
            oceanographic
        )

    spatial = _build_spatial_recommendation(
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
        visualization_result=visualization_result,
    )

    if spatial:
        candidates.append(
            spatial
        )

    species = _build_species_recommendation(
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
        visualization_result=visualization_result,
    )

    if species:
        candidates.append(
            species
        )

    unknowns = _build_unknown_columns_recommendation(
        compatibility_result
    )

    if unknowns:
        candidates.append(
            unknowns
        )

    candidates.extend(
        _build_missing_module_recommendations(
            compatibility_result
        )
    )

    modeling = _build_modeling_recommendation(
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
    )

    if modeling:
        candidates.append(
            modeling
        )

    temporal = _build_temporal_recommendation(
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
    )

    if temporal:
        candidates.append(
            temporal
        )

    unique_candidates: list[
        RecommendationItem
    ] = []

    for candidate in candidates:

        _append_unique(
            unique_candidates,
            candidate,
        )

    selected = _select_diverse_recommendations(
        ai_recommendations=[],
        fallback_recommendations=unique_candidates,
    )

    minimum, maximum = (
        _get_recommendation_count_range()
    )

    # ------------------------------------------------------------------------
    # Absolute safety fallback.
    # ------------------------------------------------------------------------

    if len(
        selected
    ) < minimum:

        available_modules = list(
            compatibility_result.available_modules
        )

        fallback_module = (
            available_modules[0]
            if available_modules
            else None
        )

        if fallback_module:

            module_display_name = (
                constants.MODULE_DISPLAY_NAMES.get(
                    fallback_module,
                    fallback_module,
                )
            )

            _append_unique(
                selected,
                RecommendationItem(
                    title=(
                        f"Start with the {module_display_name} analysis path"
                    ),
                    category="analysis",
                    priority="low",
                    reason=(
                        f"The dataset currently supports the "
                        f"{module_display_name} module and produced "
                        f"a quality score of "
                        f"{summary_result.dataset_overview.quality_score:.2f}."
                    ),
                    action=(
                        f"Review the generated {module_display_name} outputs "
                        "and define one focused research question before "
                        "moving to more specialized analysis."
                    ),
                    evidence=[
                        _evidence(
                            metric="available_modules",
                            value=(
                                ", ".join(
                                    available_modules
                                )
                                or "none"
                            ),
                            source="compatibility",
                        ),
                        _evidence(
                            metric="final_rows",
                            value=str(
                                preprocessing_result.rows_after
                            ),
                            source="preprocessing",
                        ),
                    ],
                    expected_benefit=(
                        "Provides a concrete starting point that stays within "
                        "the capabilities supported by the uploaded dataset."
                    ),
                    module=fallback_module,
                ),
            )

    if len(
        selected
    ) < minimum:

        _append_unique(
            selected,
            RecommendationItem(
                title="Review processed dataset scope",
                category="data_quality",
                priority="low",
                reason=(
                    f"The pipeline produced "
                    f"{preprocessing_result.rows_after} final row(s) "
                    f"and {preprocessing_result.columns_after} final "
                    "column(s) for downstream analysis."
                ),
                action=(
                    "Use the processed dimensions and quality summary to "
                    "select a focused analysis that matches the available "
                    "schema and remaining data limitations."
                ),
                evidence=[
                    _evidence(
                        metric="final_rows",
                        value=str(
                            preprocessing_result.rows_after
                        ),
                        source="preprocessing",
                    ),
                    _evidence(
                        metric="final_columns",
                        value=str(
                            preprocessing_result.columns_after
                        ),
                        source="preprocessing",
                    ),
                ],
                expected_benefit=(
                    "Provides a concrete starting point without inventing "
                    "unsupported scientific conclusions."
                ),
            ),
        )

    return selected[
        :maximum
    ]


# ============================================================================
# PUBLIC SERVICE
# ============================================================================


def generate_recommendations(
    validation_result: DatasetValidationResult,
    compatibility_result: CompatibilityResult,
    preprocessing_result: PreprocessingResult,
    summary_result: SummaryResult,
    visualization_result: VisualizationResult,
) -> RecommendationResult:
    """
    Generate three to four researcher-facing recommendations.

    AI is optional and advisory.

    Deterministic fallback recommendations are always created first.

    The final recommendation list is produced only after:

        AI generation
            ↓
        structural validation
            ↓
        deterministic semantic validation
            ↓
        evidence reconstruction
            ↓
        semantic deduplication
            ↓
        category/topic diversity selection
            ↓
        deterministic completion
    """

    fallback = _fallback_recommendations(
        validation_result=validation_result,
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
        summary_result=summary_result,
        visualization_result=visualization_result,
    )

    minimum, maximum = (
        _get_recommendation_count_range()
    )

    # =========================================================================
    # AI DISABLED
    # =========================================================================

    if not settings.ENABLE_AI_RECOMMENDATIONS:

        return RecommendationResult(
            status="disabled",
            recommendations=fallback[
                :maximum
            ],
            message=(
                "AI recommendations are disabled; deterministic "
                "evidence-grounded recommendations were returned."
            ),
        )

    # =========================================================================
    # API KEY
    # =========================================================================

    api_key = (
        settings.GEMINI_API_KEY.strip()
        if settings.GEMINI_API_KEY
        else ""
    )

    if not api_key:

        return RecommendationResult(
            status="no_key",
            recommendations=fallback[
                :maximum
            ],
            message=(
                "Gemini API key is not configured; deterministic "
                "evidence-grounded recommendations were returned."
            ),
        )

    # =========================================================================
    # BUILD COMPACT EVIDENCE
    # =========================================================================

    evidence = _build_evidence(
        validation_result=validation_result,
        compatibility_result=compatibility_result,
        preprocessing_result=preprocessing_result,
        summary_result=summary_result,
        visualization_result=visualization_result,
    )

    prompt = _build_prompt(
        evidence
    )

    # =========================================================================
    # EXACTLY ONE GEMINI REQUEST
    # =========================================================================

    try:

        from google import genai
        from google.genai import types

        timeout_ms = (
            _get_gemini_timeout_seconds()
            * 1000
        )

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=timeout_ms,
            ),
        )

        response = client.models.generate_content(
            model=settings.GEMINI_RECOMMENDATION_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=(
                    _GEMINI_RECOMMENDATION_SCHEMA
                ),
                temperature=0.0,
                max_output_tokens=1800,
            ),
        )

        # =====================================================================
        # PARSE
        # =====================================================================

        parsed_response = _parse_gemini_response(
            response
        )

        # =====================================================================
        # VALIDATION GATE
        # =====================================================================

        validated_ai = _validate_recommendations(
            ai_response=parsed_response,
            compatibility_result=compatibility_result,
            evidence=evidence,
        )

        # =====================================================================
        # MERGE + DIVERSITY
        # =====================================================================

        final_recommendations = (
            _merge_ai_with_fallback(
                ai_recommendations=validated_ai,
                fallback_recommendations=fallback,
            )
        )

        # =====================================================================
        # CONTRACT SAFETY
        # =====================================================================

        if len(
            final_recommendations
        ) < minimum:

            logger.warning(
                "Recommendation assembly produced only %s recommendation(s); "
                "expected at least %s.",
                len(
                    final_recommendations
                ),
                minimum,
            )

            final_recommendations = (
                _fallback_recommendations(
                    validation_result=validation_result,
                    compatibility_result=compatibility_result,
                    preprocessing_result=preprocessing_result,
                    summary_result=summary_result,
                    visualization_result=visualization_result,
                )
            )[
                :maximum
            ]

        # =====================================================================
        # SUCCESS / HYBRID SUCCESS
        # =====================================================================

        if (
            validated_ai
            and len(
                final_recommendations
            ) >= minimum
        ):

            ai_count = len(
                validated_ai
            )

            total_count = len(
                final_recommendations
            )

            if ai_count >= minimum:

                message = (
                    f"Generated {ai_count} validated AI "
                    "recommendation(s) with deterministic "
                    "evidence verification and diversity filtering."
                )

            else:

                message = (
                    f"Generated {ai_count} validated AI "
                    f"recommendation(s) and completed the final "
                    f"{total_count}-recommendation set with "
                    "deterministic evidence-grounded recommendations."
                )

            return RecommendationResult(
                status="success",
                recommendations=final_recommendations[
                    :maximum
                ],
                model_used=(
                    settings.GEMINI_RECOMMENDATION_MODEL
                ),
                message=message,
            )

        # =====================================================================
        # NOTHING FROM AI SURVIVED
        # =====================================================================

        logger.warning(
            "Gemini returned recommendation content, but no recommendation "
            "passed the deterministic validation gate."
        )

        return RecommendationResult(
            status="fallback",
            recommendations=fallback[
                :maximum
            ],
            model_used=(
                settings.GEMINI_RECOMMENDATION_MODEL
            ),
            message=(
                "AI recommendations were generated but did not pass the "
                "deterministic validation gate; deterministic "
                "recommendations were returned."
            ),
        )

    except Exception as exc:

        # External AI failures MUST NOT fail ingestion.
        logger.warning(
            "Gemini recommendation generation failed: %s",
            type(exc).__name__,
        )

        logger.debug(
            "Gemini recommendation failure details.",
            exc_info=True,
        )

        return RecommendationResult(
            status="fallback",
            recommendations=fallback[
                :maximum
            ],
            model_used=(
                settings.GEMINI_RECOMMENDATION_MODEL
            ),
            message=(
                "AI recommendations were unavailable; deterministic "
                "evidence-grounded recommendations were returned."
            ),
        )
