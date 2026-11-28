"""Shared fixtures: fake configuration and no network access."""

from collections.abc import Iterator
from unittest.mock import AsyncMock

import pytest

from src.api import TraktAPIClient
from src.config import LoggingSettings, Settings, get_settings

FAKE_ENV = {
    "TRAKT_CLIENT_ID": "test-client-id",
    "TRAKT_ACCESS_TOKEN": "test-access-token",
    "TRAKT_API_VERSION": "2",
    "LOG_LEVEL": "INFO",
}


@pytest.fixture(autouse=True)
def fake_settings(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Fake credentials from the environment; the repository .env is never read."""
    for settings_cls in (LoggingSettings, Settings):
        monkeypatch.setitem(settings_cls.model_config, "env_file", None)
    for name, value in FAKE_ENV.items():
        monkeypatch.setenv(name, value)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail any test that would reach the Trakt API: mock the client method instead."""
    monkeypatch.setattr(
        TraktAPIClient,
        "_make_request",
        AsyncMock(side_effect=AssertionError("unexpected Trakt API request")),
    )
