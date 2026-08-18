"""
AI schema suggestion data models for Gemini integration.

Pydantic models used for validating AI schema mapping responses.
Service logic is located in app/services/ai_service.py.
"""

from pydantic import BaseModel, Field


class ColumnMapping(BaseModel):
    """
    Single column mapping suggestion from Gemini.
    
    Represents the raw mapping before Python-side deterministic validation.
    """

    original_name: str = Field(
        ..., description="Original column name from the dataset."
    )
    suggested_canonical_name: str = Field(
        ..., description="Suggested canonical field name."
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score for the mapping, 0.0 to 1.0."
    )
    reasoning: str = Field(
        default="", description="Explanation of why this mapping was suggested."
    )


# Alias for backward compatibility with existing test/service code
GeminiColumnMapping = ColumnMapping


class GeminiSchemaMappingResponse(BaseModel):
    """
    Structured response from Gemini API for schema mapping.
    
    Used as the response_schema for google-genai structured JSON output.
    """

    mappings: list[ColumnMapping] = Field(
        default_factory=list,
        description="List of suggested column-to-canonical mappings.",
    )


class ColumnSuggestion(BaseModel):
    """
    Python-validated AI suggestion after deterministic safety checks.
    
    This is produced by app/services/ai_service._validate_suggestions()
    and represents a suggestion that has passed all safety gates.
    """

    original_name: str = Field(
        ..., description="Original column name from the dataset."
    )
    suggested_canonical_name: str = Field(
        ..., description="Canonical field name (or 'unknown' if rejected by validation)."
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score, clamped to [0.0, 1.0]."
    )
    reasoning: str = Field(
        ..., description="Explanation, including validation rejection reasons if applicable."
    )


class AISchemaSuggestions(BaseModel):
    """
    Final result wrapper returned from get_schema_suggestions().
    
    Provides structured status information and validated suggestions.
    Guaranteed to never raise an exception; always returns a result
    with a status indicating success, disabled, failed, etc.
    """

    status: str = Field(
        ...,
        description=(
            "Result status: 'success' (suggestions valid), 'disabled' (feature off), "
            "'no_key' (API key missing), 'skipped' (no unknown columns), "
            "'failed' (API error or timeout)."
        ),
    )
    suggestions: list[ColumnSuggestion] = Field(
        default_factory=list,
        description="Array of validated column suggestions (empty if status != 'success').",
    )
    message: str | None = Field(
        default=None,
        description="Human-readable status message (e.g., error description).",
    )
    model_used: str | None = Field(
        default=None,
        description="Gemini model identifier used for this request (e.g., 'gemini-2.5-flash').",
    )