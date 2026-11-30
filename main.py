"""
Trakt.tv MCP Server

A Model Context Protocol server that provides AI assistants with access to Trakt.tv API,
enabling TV show tracking, watchlist management, and viewing history queries.
"""

import sys

from src.config import ConfigurationError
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
    try:
        setup_logging()

        if "--http" in sys.argv:
            logger.info("Starting Streamable HTTP server on port 8000...")
            # Host and port come from FASTMCP_HOST/FASTMCP_PORT (default 127.0.0.1:8000;
            # the Docker image sets 0.0.0.0). Requests whose Host or Origin is not local
            # (DNS rebinding from a web page) are rejected, as the MCP spec requires:
            # FastMCP leaves the check off by default.
            mcp.run(transport="http", host_origin_protection=True)
        else:
            logger.info("Starting stdio server...")
            mcp.run(transport="stdio")

    except ConfigurationError as e:
        # The fix is in the environment, not in the code: no traceback.
        logger.error("%s", e)
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()
