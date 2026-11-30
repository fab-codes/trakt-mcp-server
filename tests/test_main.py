"""main(): how the server is started.

FastMCP enters the lifespan (where the settings are loaded) before it opens
stdio, so the configuration error test never reads stdin.
"""

import logging
import sys
from unittest.mock import Mock

import fastmcp
import pytest

from main import main
from src.server import mcp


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


def test_http_transport_is_local_and_validates_host_and_origin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    run = Mock()
    monkeypatch.setattr(mcp, "run", run)
    monkeypatch.setattr(sys, "argv", ["trakt-mcp", "--http"])

    main()

    # No host argument: FASTMCP_HOST applies (127.0.0.1 unless set; the Docker image sets 0.0.0.0).
    run.assert_called_once_with(transport="http", host_origin_protection=True)
