install:
	poetry install

run:
	poetry run uvicorn chat_summary_service.main:app --reload

lint:
	poetry run ruff check src tests

test:
	poetry run pytest
