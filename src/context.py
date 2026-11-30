"""
Access to the resources that the server lifespan makes available to tools.

FastMCP exposes them as the dict yielded by the lifespan (`ctx.lifespan_context`).
Lifespans combined with `|` are merged into a single dict, so each resource is
stored under its own key.
"""

from fastmcp import Context

from src.api import TraktAPIClient

API_CLIENT_KEY = "api_client"


def get_api_client(ctx: Context) -> TraktAPIClient:
    """Return the Trakt API client created by the server lifespan."""
    api_client: TraktAPIClient = ctx.lifespan_context[API_CLIENT_KEY]
    return api_client
