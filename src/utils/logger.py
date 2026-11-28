"""Logging setup.

Logs go to stderr only: with the stdio transport, stdout carries the MCP
protocol and must never receive anything else. Nothing is configured at import
time; call setup_logging() from the process entry point.
"""

import logging
import sys

from src.config import get_logging_settings

LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


def setup_logging() -> None:
    """Send log records to stderr at the configured LOG_LEVEL.

    Idempotent: if the root logger already has handlers (an earlier call, or a
    host process that configured logging itself), it is left untouched. It is
    called both by main() and by the server lifespan, so it also runs when the
    server is started from `src/server.py:mcp` (FastMCP Cloud, `fastmcp run`).
    """
    root = logging.getLogger()
    if root.handlers:
        return

    level = get_logging_settings().log_level
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    root.addHandler(handler)
    root.setLevel(level)

    logging.getLogger(__name__).info("Logging initialized - Level: %s", level)


def get_logger(name: str) -> logging.Logger:
    """Get logger instance"""
    return logging.getLogger(name)
