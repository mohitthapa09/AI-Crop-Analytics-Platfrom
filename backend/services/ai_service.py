import base64
import json
import re
import requests

from config import Config


class AIServiceError(Exception):
    pass


PROMPT = """
You are a soil image analysis assistant for AgriVision-AI.
Analyze the attached image and decide whether it visibly contains soil.
Only describe features that can actually be seen. Do not guess location, pH,
moisture, crop, or measurements.

IMPORTANT OUTPUT RULE: Return exactly one valid JSON object and nothing else.
Do not use Markdown fences or explanatory text. Use this exact schema:
{"is_soil": true, "confidence": 0.95, "observations": ["brown colour", "dry texture"]}
The confidence must be a number between 0 and 1. observations must be an array
of short strings. If the image is not soil, set is_soil to false.
"""


def _content_to_text(content):
    """Normalize OpenRouter message content (string or multimodal text blocks)."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                # Providers may return {type: text, text: ...} or {text: ...}.
                value = item.get("text")
                if isinstance(value, str):
                    parts.append(value)
        return "\n".join(parts).strip()
    if isinstance(content, dict):
        value = content.get("text")
        return value.strip() if isinstance(value, str) else ""
    return ""


def _extract_json(content):
    text = _content_to_text(content)
    if not text:
        raise AIServiceError("The AI model returned an empty response. Check the selected OpenRouter model and try again.")

    print("\n========== AI RAW RESPONSE ==========")
    print(text[:6000])
    print("=====================================\n")

    # Remove common Markdown fences, but allow explanatory text around the JSON.
    cleaned = re.sub(r"```\s*(?:json)?", "", text, flags=re.IGNORECASE).replace("```", "").strip()

    # Decode the first complete JSON object rather than assuming the response
    # starts with '{' or that the final character is '}'.
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", cleaned):
        try:
            data, _ = decoder.raw_decode(cleaned[match.start():])
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            continue

    excerpt = re.sub(r"\s+", " ", text)[:240]
    raise AIServiceError(
        "The OpenRouter model did not return a readable JSON result. "
        "Try again or select a vision model that supports image input. "
        f"Model response: {excerpt}"
    )


def analyze_soil_image(image_bytes, mime):
    if not Config.OPENROUTER_API_KEY:
        raise AIServiceError("OpenRouter API key missing. Add OPENROUTER_API_KEY to backend/.env and restart the server.")

    image_base64 = base64.b64encode(image_bytes).decode("ascii")
    data_url = f"data:{mime};base64,{image_base64}"

    payload = {
        "model": Config.OPENROUTER_MODEL,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": PROMPT},
                {"type": "image_url", "image_url": {"url": data_url}},
            ],
        }],
        "temperature": 0,
        "max_tokens": 500,
    }

    headers = {
        "Authorization": f"Bearer {Config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://127.0.0.1:5000",
        "X-Title": "AgriVision-AI",
    }

    try:
        response = requests.post(Config.OPENROUTER_URL, json=payload, headers=headers, timeout=90)
    except requests.RequestException as exc:
        raise AIServiceError(f"OpenRouter connection failed: {exc}") from exc

    print("\n========== OPENROUTER STATUS ==========")
    print(response.status_code)
    print(response.text[:6000])
    print("=======================================\n")

    if response.status_code != 200:
        # Avoid returning credentials; OpenRouter's response body normally has
        # provider/model error details useful for troubleshooting.
        raise AIServiceError(f"OpenRouter HTTP {response.status_code}: {response.text[:700]}")

    try:
        result = response.json()
        choice = result["choices"][0]
        message = choice.get("message") or {}
        content = message.get("content")
        if not content and message.get("refusal"):
            raise AIServiceError(f"The AI model refused the image: {message['refusal']}")
    except AIServiceError:
        raise
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise AIServiceError("OpenRouter returned an unexpected response format.") from exc

    data = _extract_json(content)
    if "is_soil" not in data:
        raise AIServiceError("The AI response JSON is missing the is_soil field. Please try another image.")

    data["is_soil"] = bool(data.get("is_soil", False))
    try:
        data["confidence"] = float(data.get("confidence", 0))
    except (TypeError, ValueError):
        data["confidence"] = 0.0
    data["confidence"] = max(0.0, min(1.0, data["confidence"]))

    observations = data.get("observations", [])
    if not isinstance(observations, list):
        observations = [observations]
    data["observations"] = [str(item).strip() for item in observations if str(item).strip()]
    return data
