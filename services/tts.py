import logging

from openai import APIStatusError
from config import settings
from services.openai_client import create_openai_client

logger = logging.getLogger(__name__)
client = create_openai_client()


async def synthesize_speech(text: str) -> bytes | None:
    if not settings.TTS_ENABLED:
        return None

    try:
        response = await client.audio.speech.create(
            model=settings.TTS_MODEL,
            voice=settings.TTS_VOICE,
            input=text[:4096],
        )
        return response.content
    except APIStatusError as e:
        if e.status_code == 404:
            logger.warning(
                "Speech synthesis is not supported by the configured OpenAI-compatible endpoint: %s",
                settings.OPENAI_BASE_URL or "default OpenAI endpoint",
            )
            return None
        logger.exception("Speech synthesis failed")
        return None
    except Exception:
        logger.exception("Speech synthesis failed")
        return None
