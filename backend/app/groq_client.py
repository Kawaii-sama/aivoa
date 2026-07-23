import json
from groq import Groq

from app.config import settings

_client = None


def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=settings.groq_api_key)
    return _client


def call_json(system_prompt: str, user_prompt: str, model: str | None = None) -> dict:
    """
    Calls a Groq chat model and forces JSON-only output.
    Falls back to a best-effort parse if the model wraps JSON in text.
    """
    model = model or settings.groq_model_primary
    client = get_client()

    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt + "\n\nRespond ONLY with valid JSON. No preamble, no markdown fences."},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=1024,
        response_format={"type": "json_object"},
    )
    raw = completion.choices[0].message.content

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        cleaned = raw.strip().strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
        return json.loads(cleaned)


def call_text(system_prompt: str, user_prompt: str, model: str | None = None) -> str:
    model = model or settings.groq_model_primary
    client = get_client()

    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
        max_tokens=512,
    )
    return completion.choices[0].message.content.strip()
