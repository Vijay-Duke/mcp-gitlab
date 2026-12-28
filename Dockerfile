FROM python:3.15-slim AS base

FROM base AS builder
WORKDIR /app
RUN pip install --only-binary :all: --no-cache-dir uv==0.12.13
ENV UV_PYTHON_DOWNLOADS=never

# Cache runtime dependencies independently of source edits.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-build --no-cache --no-dev --no-install-project

COPY README.md LICENSE AUTHORS.md ./
COPY src/ ./src/
RUN uv sync --locked --no-build --no-cache --no-dev --no-editable \
    && .venv/bin/python -I -c "from mcp_gitlab.__main__ import main"

FROM base AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 1000 mcpuser

WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    GITLAB_URL=https://gitlab.com \
    LOG_LEVEL=INFO
USER mcpuser

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -I -c "from mcp_gitlab.__main__ import main" || exit 1

CMD ["python", "-m", "mcp_gitlab"]

# Labels
LABEL org.opencontainers.image.source="https://github.com/Vijay-Duke/mcp-gitlab"
LABEL org.opencontainers.image.description="MCP server for GitLab integration"
LABEL org.opencontainers.image.licenses="Apache-2.0"
