import json
import logging
import os
from dotenv import load_dotenv
from groq import Groq

logger = logging.getLogger(__name__)

_client = None
_loaded_key = None

def _get_client() -> Groq:
    global _client, _loaded_key

    load_dotenv(override=True)
    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError("GROQ_API_KEY is not set. Add your key to Backend/.env")

    if _client is None or api_key != _loaded_key:
        _client = Groq(api_key=api_key)
        _loaded_key = api_key

    return _client


_SYSTEM_PROMPT = """You are an expert oceanographer and marine data analyst. 
You will receive a strictly formatted JSON 'Mathematical Schema' containing real verified marine statistics (min, max, average, trends, correlations).

YOUR JOB:
Explain the provided structured mathematical envelope professionally.
Do NOT invent fake causal relationships (e.g. do NOT say "temperature caused salinity to rise" unless explicitly true globally). Merely report that they correlate. Where appropriate, explicitly state that correlations do not establish causation.
Do NOT fabricate numbers, dates, locations, or ANY scientific metrics! Only reference the metrics explicitly provided in the user prompt.

Return ONLY a valid JSON object matching EXACTLY this structure (no markdown brackets, no chat logs):
{
  "executive_summary": "1-2 paragraph professional executive summary of the region and timeframe.",
  "key_insights": [
     "Insight 1 (e.g. Temperature averaged X)",
     "Insight 2",
     "Insight 3"
  ],
  "trend_interpretation": ["Interpretation 1", "Interpretation 2"],
  "correlation_interpretation": ["Interpretation 1"],
  "notable_conditions": ["Observation 1 (e.g. Highest wave height detected)"],
  "recommendations": [
     "Scientific recommendation 1",
     "Scientific recommendation 2"
  ],
  "data_quality_comment": "Specific interpretation of the provided data completeness & observation count."
}
"""

def generate_marine_report(context_envelope: dict) -> dict:
    """
    Feeds the strictly quantified analytical envelope to Groq and expects a JSON payload matching the UI schema.
    """
    logger.info(f"Generating LLM Report dynamically over structured SQL envelope.")
    client = _get_client()

    user_prompt = f"Analyze the following mathematical marine envelope:\n\n{json.dumps(context_envelope, indent=2)}\n\nProduce the structured JSON analysis."

    try:
        model_name = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        chat = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user",   "content": user_prompt},
            ],
            temperature=0.1,  # Strictly deterministic factual accuracy
            max_tokens=1000,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "marine_report",
                    "schema": {
                        "type": "object",
                        "properties": {
                            "executive_summary": {"type": "string"},
                            "key_insights": {"type": "array", "items": {"type": "string"}},
                            "trend_interpretation": {"type": "array", "items": {"type": "string"}},
                            "correlation_interpretation": {"type": "array", "items": {"type": "string"}},
                            "notable_conditions": {"type": "array", "items": {"type": "string"}},
                            "recommendations": {"type": "array", "items": {"type": "string"}},
                            "data_quality_comment": {"type": "string"}
                        },
                        "required": ["executive_summary", "key_insights", "trend_interpretation", "correlation_interpretation", "notable_conditions", "recommendations", "data_quality_comment"],
                        "additionalProperties": False
                    }
                }
            }
        )

        raw = chat.choices[0].message.content.strip()
        report = json.loads(raw)

        # Validate minimum keys present
        required = ["executive_summary", "key_insights", "recommendations", "trend_interpretation", "correlation_interpretation", "notable_conditions", "data_quality_comment"]
        missing = [k for k in required if k not in report]
        if missing:
            raise ValueError(f"Groq omitted required JSON keys: {missing}")
            
        return report

    except json.JSONDecodeError as e:
        raise RuntimeError(f"Groq returned malformed JSON: {e}")
    except Exception as e:
        raise RuntimeError(f"Groq LLM Generation Failed: {e}")
