.PHONY: setup test lint format-check api portal up down reset-db migrate demo-smoke

setup:
	uv lock
	uv sync --all-packages --all-groups

migrate:
	uv run --package agent-platform-backend alembic -c backend/alembic.ini upgrade head

test:
	uv run pytest

lint:
	uv run ruff check backend sdk

format-check:
	uv run ruff format --check backend sdk

api:
	uv run --package agent-platform-backend uvicorn agent_platform.main:app --reload --app-dir backend/src

portal:
	cd frontend && npm run dev

up:
	docker compose up --build -d

down:
	docker compose down

reset-db:
	docker compose down -v

demo-smoke:
	bash scripts/demo/smoke.sh
