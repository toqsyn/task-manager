from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent  


class Settings(BaseSettings):

    APP_AUTHOR: str = "Arsen"
    APP_TITLE: str = "Users app"
    DESCRIPTION: str = "Authentification and authorization service"

    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    DATABASE_URL: str

    PRODUCTION: bool = False

    SECRET_WORD: str



    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        extra="ignore",
    )


settings = Settings()
