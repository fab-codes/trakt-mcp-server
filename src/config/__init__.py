"""Runtime configuration from environment variables and the project's .env file.

Nothing is read or validated at import time. Call get_settings() (cached) when the
values are needed; missing or invalid values raise ConfigurationError with a
message that names the environment variables to fix.
"""

from functools import cache
from pathlib import Path
from typing import Literal, TypeVar

from pydantic import Field, SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# The .env at the repository root, whatever the current working directory is
# (the file python-dotenv's lookup used to find). Real environment variables win.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class ConfigurationError(Exception):
    """Raised when the configuration is missing or invalid."""


class LoggingSettings(BaseSettings):
    """Settings needed to configure logging.

    Separate from Settings so that logging can start even when the Trakt
    credentials are missing.
    """

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    log_level: LogLevel = "INFO"

    @field_validator("log_level", mode="before")
    @classmethod
    def _uppercase_log_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value


class Settings(LoggingSettings):
    """All runtime settings."""

    trakt_client_id: str = Field(min_length=1)
    trakt_access_token: SecretStr = Field(min_length=1)
    trakt_api_version: str = Field(default="2", min_length=1)


_SettingsT = TypeVar("_SettingsT", bound=BaseSettings)

# Plain-language reasons for the most common errors; pydantic's message otherwise.
_REASONS = {
    "missing": "required",
    "string_too_short": "must not be empty",
    "too_short": "must not be empty",
}


def _load(settings_cls: type[_SettingsT]) -> _SettingsT:
    try:
        return settings_cls()
    except ValidationError as exc:
        # Field names and reasons only: never echo the input values (they may be secrets).
        problems = "\n".join(
            f"  - {'.'.join(str(part) for part in error['loc']).upper()}: "
            f"{_REASONS.get(error['type'], error['msg'])}"
            for error in exc.errors()
        )
        # No ENV_FILE path in the hint: it depends on where the code is installed
        # (/app/.env in the Docker image, site-packages/.env from a wheel).
        raise ConfigurationError(
            "Invalid configuration. Set these environment variables:\n"
            f"{problems}\n"
            "In a clone of the repository you can also put them in the .env file "
            "at its root (see .env.example)."
        ) from None


@cache
def get_settings() -> Settings:
    """Load and validate the settings on first use; later calls return the same object."""
    return _load(Settings)


def get_logging_settings() -> LoggingSettings:
    """Load only the logging settings (the Trakt credentials are not required)."""
    return _load(LoggingSettings)
