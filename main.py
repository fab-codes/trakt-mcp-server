"""
Trakt.tv MCP Server

A Model Context Protocol server that provides AI assistants with access to Trakt.tv API,
enabling TV show tracking, watchlist management, and viewing history queries.
"""

import sys

from src.server import mcp
from src.utils.logger import get_logger, setup_logging

logger = get_logger(__name__)


def main() -> None:
    """
    Entry point for the Trakt MCP server.

    Usage:
        uv run trakt-mcp           # stdio (default)
        uv run trakt-mcp --http    # Streamable HTTP on port 8000
    """
    setup_logging()

    try:
        if "--http" in sys.argv:
            logger.info("Starting Streamable HTTP server on port 8000...")
            mcp.run(transport="streamable-http", host="0.0.0.0")
        else:
            logger.info("Starting stdio server...")
            mcp.run(transport="stdio")

    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()
