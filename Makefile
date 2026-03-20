PYTHON ?= uv run

.PHONY: api worker lint test

api:
	$(PYTHON) uvicorn ai_seo_platform.main:app --reload

worker:
	$(PYTHON) celery -A ai_seo_platform.workers.celery_app:celery_app worker -Q general,prompt,render,reporting,maintenance --loglevel=info

lint:
	$(PYTHON) ruff check .
	$(PYTHON) mypy src

test:
	$(PYTHON) pytest

