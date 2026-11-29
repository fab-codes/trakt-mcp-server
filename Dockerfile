FROM python:3.13-slim

# uv, pinned to the version used to write uv.lock
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /uvx /bin/

# The virtualenv lives outside /app so that a bind mount of the source cannot hide it.
# uv uses the image's Python and never downloads one.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

# Inside the container the server must listen on every interface for Docker to
# reach it (outside, it defaults to 127.0.0.1). Publish the port on loopback only.
ENV FASTMCP_HOST=0.0.0.0

# FastMCP's startup banner asks pypi.org whether a newer FastMCP exists. In the image
# the version is pinned by uv.lock, and the cached answer is lost with each new
# container; without network the check also delays startup by about 2 seconds.
ENV FASTMCP_CHECK_FOR_UPDATES=off

# Non-root user
RUN adduser --disabled-password --gecos '' appuser

WORKDIR /app

# Dependencies first: this layer is rebuilt only when the lock or the project metadata change
COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# Copy app and change ownership, then install the project itself
COPY --chown=appuser:appuser . .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# Switch a user non-root
USER appuser

EXPOSE 8000

CMD ["python", "-m", "main", "--http"]
