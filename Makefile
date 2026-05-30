.PHONY: dev test lint format typecheck migrate revision docker-up docker-down

dev:
	uvicorn app.main:app --reload

test:
	pytest

lint:
	ruff check .

format:
	black .
	ruff check . --fix

typecheck:
	mypy app

migrate:
	alembic upgrade head

revision:
	alembic revision --autogenerate -m "$(m)"

docker-up:
	docker compose up --build

docker-down:
	docker compose down
