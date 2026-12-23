"""Server-side Gemini client. Credentials stay on requests to Google's API."""

import httpx

from app.core.config import settings


class GeminiUnavailable(Exception):
    pass


def generate(
    instruction: str, data: str, *, schema: dict | None = None, search: bool = False
) -> dict:
    if not settings.gemini_api_key or settings.genai_provider.lower() != "gemini":
        raise GeminiUnavailable("Gemini is not configured.")
    body = {
        "systemInstruction": {"parts": [{"text": instruction}]},
        "contents": [{"role": "user", "parts": [{"text": data}]}],
    }
    if schema:
        body["generationConfig"] = {
            "responseMimeType": "application/json",
            "responseJsonSchema": schema,
        }
    if search:
        body["tools"] = [{"google_search": {}}]
    try:
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent",
            headers={"x-goog-api-key": settings.gemini_api_key},
            json=body,
            timeout=35,
        )
        response.raise_for_status()
        candidate = response.json()["candidates"][0]
        if not candidate.get("content", {}).get("parts"):
            raise GeminiUnavailable("Gemini returned no content.")
        return candidate
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as exc:
        raise GeminiUnavailable("Gemini is unavailable.") from exc


def answer_text(candidate: dict) -> str:
    return "".join(
        p.get("text", "") for p in candidate["content"]["parts"] if not p.get("thought")
    )
