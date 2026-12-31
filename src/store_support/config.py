from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated settings from environment variables, or from a local .env file."""

    model_config = SettingsConfigDict(
        env_prefix="STORE_SUPPORT_",
        env_file=".env",
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
    )

    # No default: a deployment that forgets this must fail, not run with local permissions.
    environment: Literal["local", "test", "cloud"]
