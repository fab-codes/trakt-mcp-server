"""Package version, read from the installed distribution metadata.

pyproject.toml is the only place where the version is written.
"""

from importlib.metadata import PackageNotFoundError, version

DISTRIBUTION_NAME = "trakt-mcp-server"

try:
    __version__ = version(DISTRIBUTION_NAME)
except PackageNotFoundError:
    # Source tree that was never installed (e.g. `python main.py` without `uv sync`).
    __version__ = "0.0.0+unknown"
