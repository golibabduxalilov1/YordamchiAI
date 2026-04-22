import io
from services.openai_client import create_openai_client

client = create_openai_client()


async def transcribe_audio(audio_bytes: bytes) -> str:
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = "voice.ogg"
    transcript = await client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file,
        language="uz",
    )
    return transcript.text
