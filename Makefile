
.PHONY: install sync lock update run test test-cov lint format check clean studio

# Environment
install:
	uv sync --all-groups

sync:
	uv sync --all-groups

lock:
	uv lock

update:
	uv lock --upgrade
	uv sync --all-groups

# Application
run:
	uv run uvicorn app.main:app --reload

# Testing
test:
	uv run pytest

test-cov:
	uv run pytest --cov=app --cov-report=term-missing

# Code Quality
lint:
	uv run ruff check backend tests

format:
	uv run ruff check --fix backend tests
	uv run ruff format backend tests

check:
	uv run ruff check backend tests
	uv run ruff format --check backend tests
	uv run pytest

# Cleanup
clean:
	rm -rf .venv .pytest_cache .ruff_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete


studio:
	uv run langgraph dev
