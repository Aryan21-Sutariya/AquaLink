# Backend/speciesId/groq_service.py
# Calls Groq's LLM (llama-3.3-70b-versatile) to generate structured species
# profile data. Results are cached in-memory so the same species is only
# fetched once per server session.

import json
import logging
import os
from functools import lru_cache

from dotenv import load_dotenv
from groq import Groq

logger = logging.getLogger(__name__)

# ── Groq client (lazy init — re-reads .env on every call) ────────────────────
_client = None
_loaded_key = None

def _get_client() -> Groq:
    """
    Reads GROQ_API_KEY from the .env file on every call (override=True).
    This means you never need to restart the server after pasting the key —
    the next request picks it up automatically.
    """
    global _client, _loaded_key

    # Always re-read .env so a paste → save is picked up without restart
    load_dotenv(override=True)
    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError(
            "GROQ_API_KEY is not set. "
            "Add your key to Backend/.env"
        )

    # Re-create client only if the key changed
    if _client is None or api_key != _loaded_key:
        _client = Groq(api_key=api_key)
        _loaded_key = api_key

    return _client


# ── Prompt ────────────────────────────────────────────────────────────────────
_SYSTEM_PROMPT = """You are a marine biology expert. Given a fish/aquatic species name,
return ONLY a valid JSON object (no markdown, no explanation) with EXACTLY these fields:

{
  "regions": ["list", "of", "geographic", "regions"],
  "temperature_range": "e.g. 24–28°C",
  "depth_range": "e.g. 1–30m",
  "iucn_status": "one of: Least Concern | Near Threatened | Vulnerable | Endangered | Critically Endangered | Data Deficient",
  "iucn_code": "one of: LC | NT | VU | EN | CR | DD",
  "description": "2-3 sentence scientific description of the species",
  "diet": "brief diet description",
  "behavior": "brief behavior description (1 sentence)",
  "interesting_facts": ["fact 1", "fact 2", "fact 3"],
  "max_length_cm": number_or_null,
  "max_weight_kg": number_or_null
}

Be scientifically accurate. For regions, use well-known geographic names like
Indo-Pacific, Atlantic Ocean, Mediterranean, South Asia, etc."""

def _build_user_prompt(scientific_name: str, common_name: str, family: str) -> str:
    return (
        f"Species: {scientific_name}\n"
        f"Common name: {common_name}\n"
        f"Family: {family}\n\n"
        "Return the JSON profile for this species."
    )


# ── In-memory cache ───────────────────────────────────────────────────────────
_cache: dict[str, dict] = {}


def get_species_info(class_label: str, scientific_name: str, common_name: str, family: str) -> dict:
    """
    Returns a rich species profile dict from Groq LLM.
    Results are cached by class_label so repeated calls are instant.

    Raises ValueError if GROQ_API_KEY is not configured.
    Raises RuntimeError on any Groq API failure.
    """
    # Return cached result if already fetched
    if class_label in _cache:
        logger.info(f"Cache hit for {class_label}")
        return _cache[class_label]

    logger.info(f"Fetching species profile from Groq for: {scientific_name}")
    client = _get_client()

    try:
        model_name = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        chat = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user",   "content": _build_user_prompt(scientific_name, common_name, family)},
            ],
            temperature=0.2,       # low temp for factual accuracy
            max_completion_tokens=1500,
            reasoning_effort="low",
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "species_profile",
                    "schema": {
                        "type": "object",
                        "properties": {
                            "regions": {"type": "array", "items": {"type": "string"}},
                            "temperature_range": {"type": "string"},
                            "depth_range": {"type": "string"},
                            "iucn_status": {"type": "string"},
                            "iucn_code": {"type": "string"},
                            "description": {"type": "string"},
                            "diet": {"type": "string"},
                            "behavior": {"type": "string"},
                            "interesting_facts": {"type": "array", "items": {"type": "string"}},
                            "max_length_cm": {"type": ["number", "null"]},
                            "max_weight_kg": {"type": ["number", "null"]}
                        },
                        "required": ["regions", "temperature_range", "depth_range", "iucn_status", "iucn_code", "description", "diet", "behavior", "interesting_facts", "max_length_cm", "max_weight_kg"],
                        "additionalProperties": False
                    }
                }
            }
        )

        raw = chat.choices[0].message.content.strip()
        profile = json.loads(raw)

        # Validate required keys are present
        required = ["regions", "temperature_range", "iucn_status", "description",
                    "diet", "interesting_facts", "iucn_code"]
        missing = [k for k in required if k not in profile]
        if missing:
            raise ValueError(f"Groq response missing keys: {missing}")

        # Store in cache
        _cache[class_label] = profile
        logger.info(f"Groq species profile fetched and cached for {class_label}")
        return profile

    except json.JSONDecodeError as e:
        raise RuntimeError(f"Groq returned invalid JSON: {e}")
    except Exception as e:
        raise RuntimeError(f"Groq API error: {e}")
