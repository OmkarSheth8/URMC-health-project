import os
import json
from typing import Tuple
from openai import OpenAI
from agents.models import Referral

# --- API client setup ---------------------------------------------

# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    print("api key - {}", OPENAI_API_KEY)
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Configure it in your environment or Streamlit secrets."
    )

client = OpenAI(api_key=OPENAI_API_KEY)


SYSTEM_INSTRUCTIONS = """
You are a clinical referral intake assistant.

From the raw referral note, extract these fields and output ONLY a JSON object:

{
  "patient_name": string or null,
  "dob": string or null,
  "mrn": string or null,
  "referring_clinician": string or null,
  "referring_org": string or null,
  "target_department": string or null,
  "reason_for_referral": string or null,
  "urgency": string or null,
  "created_date": string or null,
  "state": "DRAFT",
  "raw_text": string
}

Rules:
- If a field is missing, set it to null.
- Do NOT include any explanation or prose, ONLY the JSON.
- If unsure, still guess a best-effort value from the text.
"""


def _strip_code_fence(text: str) -> str:
    """
    Many models wrap JSON in ```json ... ``` fences.
    Strip those off if present.
    """
    text = text.strip()
    if text.startswith("```"):
        # Remove starting fence
        text = text.lstrip("`").strip()
        # Drop possible leading 'json'
        if text.lower().startswith("json"):
            text = text[4:].strip()
        # Remove trailing fence if present
        if text.endswith("```"):
            text = text[:-3].strip()
    return text


def extract_referral_fields(referral_text: str):
    """
    LLM wrapper using OpenAI Chat Completions.

    Returns:
        json_string (str)  – cleaned JSON string
        error_message (str or None)
    """
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",  # safe, widely available model
            messages=[
                {"role": "system", "content": SYSTEM_INSTRUCTIONS},
                {"role": "user", "content": referral_text},
            ],
            temperature=0.1,
        )

        raw_text = completion.choices[0].message.content or ""
        raw_text = _strip_code_fence(raw_text)

        # Try to parse JSON
        try:
            parsed = json.loads(raw_text)
        except Exception as e:
            # Return empty object but surface why it failed
            return "{}", f"Model returned non-JSON text: {e}; first 200 chars: {raw_text[:200]}"

        # Normalise fields and always include raw_text
        cleaned = {
            "patient_name": parsed.get("patient_name"),
            "dob": parsed.get("dob"),
            "mrn": parsed.get("mrn"),
            "referring_clinician": parsed.get("referring_clinician"),
            "referring_org": parsed.get("referring_org"),
            "target_department": parsed.get("target_department"),
            "reason_for_referral": parsed.get("reason_for_referral"),
            "urgency": parsed.get("urgency"),
            "created_date": parsed.get("created_date"),
            "state": parsed.get("state", "DRAFT"),
            "raw_text": referral_text,
        }

        json_str = json.dumps(cleaned, indent=2)
        return json_str, None

    except Exception as exc:
        # Any API / network / auth error ends up here
        return "{}", f"OpenAI extraction error: {exc}"
