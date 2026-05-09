"""Application settings for the Lion AI backend."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings loaded from environment variables and a local .env file."""

    APP_NAME: str = "Lion AI Test"
    APP_ENV: str = "development"

    OLLAMA_MODEL: str = "llama3.1"

    PDF_PATH: str = "./data/playbook_lion.pdf"
    VECTORSTORE_PATH: str = "./vectorstore"

    SUPABASE_URL: str | None = None
    SUPABASE_KEY: str | None = None

    TRELLO_API_KEY: str | None = None
    TRELLO_TOKEN: str | None = None
    TRELLO_BOARD_ID: str | None = None
    TRELLO_LIST_HOT_LEADS_ID: str | None = None
    TRELLO_LIST_LOW_PRIORITY_ID: str | None = None

    model_config = SettingsConfigDict(
        env_file=(".env", "data/.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()


def validate_config() -> bool:
    """Keep a simple validation hook for application startup."""

    return True
