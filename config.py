from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    TELEGRAM_BOT_TOKEN: str
    OWNER_USER_ID: int
    OPENAI_API_KEY: str
    OPENAI_BASE_URL: str | None = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    TTS_ENABLED: bool = False
    TTS_MODEL: str = "tts-1"
    TTS_VOICE: str = "alloy"

    TELEGRAM_API_ID: int
    TELEGRAM_API_HASH: str
    TELEGRAM_PHONE: str
    TELEGRAM_SESSION: str = "session/user_session"

    GOOGLE_CREDENTIALS_FILE: str = "credentials.json"
    GOOGLE_TOKEN_FILE: str = "token.json"

    RATE_LIMIT_MESSAGES: int = 10
    RATE_LIMIT_WINDOW: int = 60

    class Config:
        env_file = ".env"


settings = Settings()
