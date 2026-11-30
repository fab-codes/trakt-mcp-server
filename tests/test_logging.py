"""Logging: LOG_LEVEL parsing and where setup_logging() sends the records.

With the stdio transport stdout carries the MCP protocol, so a log line written
there would corrupt it: logs must go to stderr only.
"""

import logging
from collections.abc import Iterator
from contextlib import contextmanager

import pytest

from src.config import ConfigurationError, get_logging_settings
from src.utils.logger import setup_logging


@contextmanager
def bare_root_logger() -> Iterator[logging.Logger]:
    """The root logger without handlers, as in a fresh process; restored on exit.

    Enter it in the test body, not in a fixture: pytest attaches its own capture
    handlers to the root logger at the start of each test phase.
    """
    root = logging.getLogger()
    handlers, level = root.handlers, root.level
    root.handlers = []
    try:
        yield root
    finally:
        root.handlers = handlers
        root.setLevel(level)


def test_log_level_is_case_insensitive(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "debug")

    assert get_logging_settings().log_level == "DEBUG"


def test_invalid_log_level_raises_a_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "verbose")

    with pytest.raises(ConfigurationError, match="LOG_LEVEL"):
        get_logging_settings()


def test_setup_logging_writes_to_stderr_only(capsys: pytest.CaptureFixture[str]) -> None:
    with bare_root_logger():
        setup_logging()
        logging.getLogger("tests").warning("hello from the logger")

    out, err = capsys.readouterr()
    assert out == ""
    assert "hello from the logger" in err


def test_setup_logging_is_idempotent() -> None:
    with bare_root_logger() as root:
        setup_logging()
        setup_logging()

        assert len(root.handlers) == 1
