# AI SEO Platform

Backend-first internal platform for:

- site auditing for AI/search visibility readiness
- prompt-based visibility observation
- recommendation generation and validation planning

## Current status
The repository has completed `Phase 1: foundation and platform setup` and is ready to move into
`Phase 2: project control domain implementation`.

Implemented in Phase 1:
- Python project bootstrap
- FastAPI application skeleton
- Celery worker skeleton
- configuration and settings module
- database session/base scaffolding
- local Docker services for Postgres, Redis, and MinIO
- Alembic foundation files
- initial Project Control models and baseline migration
- validated local runtime with live Postgres, Redis, API, and Celery worker

Not implemented yet:
- project control APIs and persistence flows
- crawl pipeline
- prompt execution
- scoring engine
- optimization engine

## Stack
- Python 3.13
- FastAPI
- Pydantic v2
- SQLAlchemy 2
- Alembic
- Celery
- Redis
- PostgreSQL
- Playwright
- S3-compatible object storage

## Local setup
1. Copy `.env.example` to `.env.local`.
2. Start local services:

```bash
docker compose up -d
```

3. Create a Python environment with `uv` and install dependencies:

```bash
uv sync
```

4. Run the API:

```bash
uv run uvicorn ai_seo_platform.main:app --reload
```

5. Run the general worker:

```bash
uv run celery -A ai_seo_platform.workers.celery_app:celery_app worker -Q general,prompt,render,reporting,maintenance --loglevel=info
```

## Repository map
- `src/ai_seo_platform/`
  - application package
- `alembic/`
  - migration environment
- `docs/`
  - product, architecture, schema, API, and roadmap docs
- `infra/`
  - infrastructure-related bootstrap files
- `tests/`
  - test suite

## Next phase
Phase 2 should implement:
- workspaces, projects, domains, competitors
- prompt libraries, prompt clusters, prompts
- audit profiles and schedules
- the first real CRUD APIs for Project Control
