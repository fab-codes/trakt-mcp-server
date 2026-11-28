"""main(): a configuration error ends the process with status 1 and no traceback.

FastMCP enters the lifespan (where the settings are loaded) before it opens
stdio, so the test never reads stdin.
"""

import logging
import sys

import fastmcp
import pytest

from main import main


def test_missing_credentials_exit_with_status_1(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.delenv("TRAKT_CLIENT_ID")
    monkeypatch.setattr(sys, "argv", ["trakt-mcp"])  # stdio transport
    # The banner asks pypi.org whether a newer FastMCP exists.
    monkeypatch.setattr(fastmcp.settings, "show_server_banner", False)

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 1
    [error] = [record for record in caplog.records if record.levelno >= logging.ERROR]
    assert error.name == "main"
    assert "TRAKT_CLIENT_ID: required" in error.getMessage()
    assert error.exc_info is None  # logged without a traceback
