import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent  


class Settings(BaseSettings):
    CELERY_BROKER_URL: str = "amqp://guest:guest@rabbitmq:5672//"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/0"
    TELEGRAM_BOT_TOKEN: str = "8244771691:AAGSZQBqqqVqsCnCzXBBHuImIEAw4Hi2u4k"
    TELEGRAM_API_URL: str = "https://api.telegram.org"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        extra="ignore",
    )


settings = Settings()
