from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/youtube_bot"

    # Google OAuth2 / YouTube Data API credentials.
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/callback"

    # How often the worker polls channels for new videos.
    poll_interval_minutes: int = 15
    # Only consider videos published within this window on first sight of a channel.
    lookback_hours: int = 48
    # Minimum delay between two posts of the same connected account (anti-spam throttle).
    min_seconds_between_posts: int = 30
    # Whether the background scheduler starts with the API process.
    scheduler_enabled: bool = True

    @property
    def oauth_scopes(self) -> list[str]:
        return ["https://www.googleapis.com/auth/youtube.force-ssl"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
