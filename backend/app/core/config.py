from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "Gym Membership API"
    APP_ENV: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Frontend
    FRONTEND_URL: str = "http://localhost:4200"

    # Google Apps Script web app
    GOOGLE_APPS_SCRIPT_URL: str = ""
    GOOGLE_APPS_SCRIPT_SECRET: str = Field(default="", repr=False)

    # Owner notification channel: manual, disabled, email, or whatsapp.
    OWNER_NOTIFICATION_CHANNEL: Literal[
        "manual",
        "disabled",
        "email",
        "whatsapp",
    ] = "manual"

    # WhatsApp Cloud API (only required when OWNER_NOTIFICATION_CHANNEL=whatsapp).
    WHATSAPP_ACCESS_TOKEN: str = Field(default="", repr=False)
    WHATSAPP_PHONE_NUMBER_ID: str = ""
    WHATSAPP_API_VERSION: str = ""
    WHATSAPP_OWNER_RECIPIENT: str = ""
    WHATSAPP_OWNER_TEMPLATE_NAME: str = ""
    WHATSAPP_OWNER_TEMPLATE_LANGUAGE: str = "en"

    # Logging
    LOG_LEVEL: str = "INFO"

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()


settings = get_settings()