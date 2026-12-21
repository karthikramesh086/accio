import os
import logging

from google import genai

logger = logging.getLogger(__name__)


def generate_ai_response(prompt):
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    if not api_key:
        return None

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model,
            contents=prompt
        )

        return response.text.strip() if response.text else None

    except Exception as error:
        logger.warning(
            "Gemini request failed: %s, code: %s",
            type(error).__name__,
            getattr(error, "code", "unknown")
        )
        return None
