"""Smoke test: the server runs in memory, exposes every tool and answers a call.

Fake environment, mocked TraktAPIClient methods, no network (see conftest.py).
"""

from unittest.mock import AsyncMock

import pytest
from fastmcp import Client

from src.api import TraktAPIClient
from src.config import ENV_FILE, ConfigurationError, get_settings
from src.server import mcp

EXPECTED_TOOLS = {
    "add_to_watchlist",
    "get_show_all_episodes",
    "get_show_progress",
    "get_show_season_episodes",
    "get_trending_shows",
    "get_watched_shows",
    "get_watchlist",
    "mark_episode_as_watched",
    "remove_from_watchlist",
    "search_shows",
}


async def test_all_tools_are_registered() -> None:
    async with Client(mcp) as client:
        tools = await client.list_tools()

    assert {tool.name for tool in tools} == EXPECTED_TOOLS


async def test_search_shows_returns_formatted_text(monkeypatch: pytest.MonkeyPatch) -> None:
    search = AsyncMock(
        return_value=[
            {"show": {"title": "Dark", "year": 2017, "rating": 8.4321, "ids": {"trakt": 12345}}},
        ]
    )
    monkeypatch.setattr(TraktAPIClient, "search_shows", search)

    async with Client(mcp) as client:
        result = await client.call_tool("search_shows", {"query": "Dark"})

    search.assert_awaited_once_with("Dark")
    assert result.content[0].text == (
        "🔍 **Search Results for 'Dark'** (Top 1 matches)\n\n"
        "• **Dark** (2017) — ⭐ 8.4/10 • ID: 12345"
    )


def test_missing_credentials_raise_a_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TRAKT_CLIENT_ID")

    with pytest.raises(ConfigurationError, match="TRAKT_CLIENT_ID: required") as excinfo:
        get_settings()

    # The hint must not depend on where the code is installed (/app/.env, site-packages/.env).
    assert str(ENV_FILE) not in str(excinfo.value)
