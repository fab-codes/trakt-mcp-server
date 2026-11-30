from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastmcp import FastMCP

from src.api import TraktAPIClient
from src.context import API_CLIENT_KEY
from src.tools import register_all_tools
from src.utils.logger import get_logger, setup_logging
from src.version import __version__

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(server: FastMCP) -> AsyncIterator[dict[str, Any]]:
    """
    Manages the lifecycle of server resources.

    Lifecycle phases:
    - Startup: Initializes the Trakt API client (executed once at server start)
    - Runtime: Makes the API client available to all tools via context
    - Shutdown: Closes connections gracefully (executed once at server stop)
    """
    # No-op when main() already did it; needed when the entrypoint is src/server.py:mcp.
    setup_logging()

    logger.info("Initializing Trakt API client...")
    api_client = TraktAPIClient()

    try:
        # Yield the context - available during entire server lifetime
        yield {API_CLIENT_KEY: api_client}
        logger.info("Server is running")
    finally:
        # Cleanup on server shutdown
        logger.info("Cleaning up resources...")
        await api_client.close()
        logger.info("Cleanup complete")


# Create the FastMCP server with lifespan
mcp = FastMCP(name="Trakt.tv MCP Server", version=__version__, lifespan=lifespan)

# Register all tools
register_all_tools(mcp)

__all__ = ["mcp"]
