"""
Centralized environment-based configuration.

Kept deliberately small for Phase 1: just enough to boot the app, connect to
a database, and know where uploaded files live. Later phases add settings as
they need them (e.g. simulation weighting knobs) rather than guessing now.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./businessdna.db"
    cors_origins: str = "http://localhost:5173"
    upload_dir: str = "./storage/uploads"
    anthropic_api_key: str | None = None

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
