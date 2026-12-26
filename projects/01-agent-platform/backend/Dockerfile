FROM ghcr.io/astral-sh/uv:0.6.14 AS uv
FROM python:3.12-slim

COPY --from=uv /uv /uvx /bin/
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app
COPY pyproject.toml ./
COPY backend/pyproject.toml backend/pyproject.toml
COPY sdk/pyproject.toml sdk/pyproject.toml
COPY backend/src backend/src
COPY backend/alembic backend/alembic
COPY backend/alembic.ini backend/alembic.ini

RUN uv sync --no-dev --package agent-platform-backend

EXPOSE 8000
CMD ["uv", "run", "--no-sync", "--package", "agent-platform-backend", "uvicorn", "agent_platform.main:app", "--host", "0.0.0.0", "--port", "8000"]
