"""
Recommendation schemas for the AquaLink ingestion pipeline.

This module defines the structured API contract for AI #2:
the researcher recommendation layer.

Architecture:

    deterministic ingestion pipeline
                ↓
        completed evidence
                ↓
        Gemini recommendation generation
                ↓
          simple JSON schema
                ↓
       Python/Pydantic validation
                ↓
       deterministic evidence rebuild
                ↓
        RecommendationResult
                ↓
        final frontend response


IMPORTANT DESIGN RULES
----------------------

The Gemini-facing contract intentionally uses simple Pydantic fields only.

Do NOT add:

    - examples=...
    - complex nested schema constraints
    - custom JSON-schema metadata
    - arbitrary JSON-schema extensions

to models that participate in Gemini structured output.

The recommendation service provides the strict business-validation layer
after Gemini responds.

The recommendation layer is advisory only.

It MUST NOT:

    - modify the uploaded dataset;
    - modify compatibility decisions;
    - modify preprocessing decisions;
    - generate or execute code;
    - execute machine-learning models;
    - invent canonical fields;
    - invent unavailable AquaLink modules;
    - make unsupported scientific claims;
    - create trusted evidence independently;
    - cause ingestion failure.


FINAL RECOMMENDATION CONTRACT
-----------------------------

The researcher-facing recommendation result contains:

    status
    recommendations
    recommendation_count
    model_used
    message

The recommendation list is intentionally limited to three or four
recommendations.

Deterministic Python remains the source of truth for:

    - evidence;
    - module availability;
    - canonical fields;
    - target-field validity;
    - recommendation safety;
    - final recommendation count.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


# ============================================================================
# TYPE ALIASES
# ============================================================================

RecommendationCategory = Literal[
    "data_quality",
    "analysis",
    "modeling",
    "module_expansion",
    "schema_review",
]

RecommendationPriority = Literal[
    "high",
    "medium",
    "low",
]

RecommendationStatus = Literal[
    "success",
    "fallback",
    "disabled",
    "no_key",
    "failed",
]

RecommendationEvidenceSource = Literal[
    "validation",
    "compatibility",
    "preprocessing",
    "summary",
    "visualization",
]


# ============================================================================
# RECOMMENDATION EVIDENCE
# ============================================================================


class RecommendationEvidence(BaseModel):
    """
    One evidence item supporting a recommendation.

    Gemini is allowed to return an evidence structure because it is part of
    the response contract, but the recommendation service DOES NOT trust
    these values.

    After Gemini responds, recommendation_service.py rebuilds the evidence
    exclusively from deterministic AquaLink pipeline results.
    """

    model_config = ConfigDict(
        extra="forbid",
    )

    metric: str = Field(
        ...,
        description=(
            "Name of the deterministic AquaLink metric or evidence item."
        ),
    )

    value: str = Field(
        ...,
        description=(
            "Human-readable value associated with the evidence."
        ),
    )

    source: RecommendationEvidenceSource = Field(
        ...,
        description=(
            "AquaLink pipeline stage that produced the evidence."
        ),
    )


# ============================================================================
# SINGLE RESEARCHER RECOMMENDATION
# ============================================================================


class RecommendationItem(BaseModel):
    """
    One researcher-facing recommendation.

    This model serves two purposes:

        1. Gemini structured-output transport.
        2. Final validated frontend response.

    Important:

        The transport schema intentionally remains simple.

        Strong business validation is performed by
        recommendation_service.py after Gemini generation.

    Therefore this model does NOT attempt to encode every business rule.

    recommendation_service.py validates:

        - recommendation count;
        - duplicate recommendations;
        - dataset specificity;
        - scientific wording;
        - module availability;
        - canonical field availability;
        - target-field validity;
        - modeling requirements;
        - trusted evidence reconstruction.
    """

    model_config = ConfigDict(
        extra="forbid",
    )

    title: str = Field(
        ...,
        description=(
            "Concise researcher-facing title describing the recommended "
            "next action."
        ),
    )

    category: RecommendationCategory = Field(
        ...,
        description=(
            "Recommendation category used by the frontend."
        ),
    )

    priority: RecommendationPriority = Field(
        ...,
        description=(
            "Relative priority assigned to the recommendation."
        ),
    )

    reason: str = Field(
        ...,
        description=(
            "Dataset-specific explanation of why this recommendation "
            "is relevant."
        ),
    )

    action: str = Field(
        ...,
        description=(
            "Concrete next action that the researcher can take."
        ),
    )

    evidence: list[RecommendationEvidence] = Field(
        ...,
        description=(
            "Evidence supplied with the recommendation. AI-provided "
            "evidence is replaced with deterministic backend evidence "
            "before the final response is returned."
        ),
    )

    expected_benefit: str = Field(
        ...,
        description=(
            "Expected practical benefit of following the recommendation."
        ),
    )

    module: str | None = Field(
        default=None,
        description=(
            "Currently compatible AquaLink module associated with the "
            "recommendation, when applicable."
        ),
    )

    suggested_model: str | None = Field(
        default=None,
        description=(
            "Potential analytical or machine-learning model to evaluate. "
            "The model is never executed by the recommendation layer."
        ),
    )

    target_field: str | None = Field(
        default=None,
        description=(
            "Detected canonical field that may be used as an analysis "
            "or modeling target."
        ),
    )


# ============================================================================
# GEMINI AI RESPONSE
# ============================================================================


class RecommendationAIResponse(BaseModel):
    """
    Gemini structured-output response.

    This model intentionally remains simple because it participates in the
    AI transport contract.

    The recommendation service performs strict deterministic validation
    after Gemini responds.

    Expected recommendation count:

        3 to 4
    """

    model_config = ConfigDict(
        extra="forbid",
    )

    recommendations: list[RecommendationItem] = Field(
        ...,
        description=(
            "Three to four evidence-grounded researcher recommendations."
        ),
    )


# ============================================================================
# FINAL FRONTEND RESPONSE
# ============================================================================


class RecommendationResult(BaseModel):
    """
    Final recommendation-service result returned to the API layer.

    This is the researcher-facing contract consumed by the frontend.

    Status meanings:

        success
            At least the required recommendation set was assembled using
            validated AI recommendations and/or deterministic completion.

        fallback
            Gemini was attempted but unavailable, invalid, unsafe, or
            otherwise unusable. Deterministic recommendations were returned.

        disabled
            AI recommendations are disabled by configuration.

        no_key
            AI recommendations are enabled but no Gemini API key is
            configured.

        failed
            Recommendation generation failed and a complete recommendation
            set could not be assembled.

    Recommendation generation is isolated from ingestion and MUST NEVER
    cause the dataset-ingestion pipeline to fail.
    """

    model_config = ConfigDict(
        extra="forbid",
    )

    status: RecommendationStatus = Field(
        ...,
        description=(
            "Recommendation execution status."
        ),
    )

    recommendations: list[RecommendationItem] = Field(
        ...,
        min_length=3,
        max_length=4,
        description=(
            "Final validated researcher-facing recommendation set. "
            "AquaLink returns three to four recommendations."
        ),
    )

    recommendation_count: int = Field(
        default=0,
        ge=3,
        le=4,
        description=(
            "Number of recommendations returned to the frontend. "
            "Calculated from the final recommendation list."
        ),
    )

    model_used: str | None = Field(
        default=None,
        max_length=150,
        description=(
            "Gemini model used when AI generation was attempted."
        ),
    )

    message: str | None = Field(
        default=None,
        max_length=600,
        description=(
            "Execution, fallback, or status message suitable for "
            "frontend display."
        ),
    )

    @model_validator(mode="after")
    def sync_recommendation_count(self) -> "RecommendationResult":
        """
        Keep recommendation_count synchronized with the actual list.

        The service therefore does not need to manually maintain a second
        count that could become inconsistent with the returned list.
        """

        actual_count = len(
            self.recommendations
        )

        if not 3 <= actual_count <= 4:
            raise ValueError(
                "AquaLink must return between 3 and 4 recommendations."
            )

        self.recommendation_count = actual_count

        return self