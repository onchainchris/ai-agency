# Stack And Foundation V1

## 1. Recommended stack
Use:

- `Python 3.13`
- `FastAPI`
- `Pydantic v2`
- `SQLAlchemy 2`
- `Alembic`
- `Celery`
- `Redis`
- `PostgreSQL 16`
- `Playwright`
- `S3-compatible object storage`

Recommended production stack:
- `AWS ECS/Fargate`
- `RDS PostgreSQL`
- `ElastiCache Redis`
- `S3`

Recommended local stack:
- `uv`
- `Docker Compose`
- `PostgreSQL`
- `Redis`
- `MinIO`

## 2. Why this stack
This product is:
- crawl-heavy
- parsing-heavy
- artifact-heavy
- queue-heavy
- worker-heavy

Python is the best v1 fit because the core problem is backend processing, not UI interactivity.

Do not use Node as the main backend in v1.
Do not use microservices in v1.
Do not add Kafka, a warehouse, Kubernetes, or predictive ML infrastructure in v1.

## 3. Backend application layer
### 3.1 Language and framework
- `Python 3.13`
- `FastAPI`
- `Pydantic v2`

Use FastAPI for:
- control-plane API
- read APIs over materialized views
- auth and tenancy checks
- export orchestration endpoints

### 3.2 Data access
- `SQLAlchemy 2 ORM` for domain entities and most write paths
- `SQLAlchemy Core` or explicit SQL for:
  - materialized views
  - trend snapshots
  - reporting-heavy queries
  - hot read paths

### 3.3 Migrations
- `Alembic`

Migration policy:
- every schema change goes through migrations
- no manual production schema drift
- version migrations alongside application code

## 4. Queue and workers
### 4.1 Queue stack
- `Redis` as broker
- `Celery` as job system
- `Celery Beat` initially for scheduling

### 4.2 Initial worker deployment groups
Start with:
- `api`
- `general-worker`
- `prompt-worker`
- `render-worker`
- `scheduler`

Do not split every queue into its own deployment initially. The separation above is enough for v1.

### 4.3 Worker responsibilities
`general-worker`
- discovery
- crawl
- feature extraction
- scoring
- optimization
- reporting

`prompt-worker`
- prompt execution
- repeated prompt attempts
- citation extraction
- mention extraction

`render-worker`
- Playwright rendering
- screenshot capture
- content parity support

`scheduler`
- scheduled audits
- retries
- maintenance jobs

## 5. Storage
### 5.1 Primary database
- `PostgreSQL 16`

Use Postgres for:
- config entities
- immutable audit evidence metadata
- normalized features
- scores
- issues and recommendations
- trend snapshots
- export job records

Do not add a second analytics database in v1.

### 5.2 Object storage
- production: `S3`
- local: `MinIO`

Use object storage for:
- raw HTML
- rendered HTML
- screenshots
- raw provider responses
- extracted text artifacts
- report exports

Rules:
- store artifact metadata and URIs in Postgres
- use deterministic artifact keys
- attach checksums to artifacts

## 6. Crawl and rendering foundation
### 6.1 HTTP and parsing
- `httpx`
- `lxml`
- `BeautifulSoup`

### 6.2 Rendering
- `Playwright` in a dedicated worker runtime

Policy:
- fetch raw HTML first
- render only when heuristics indicate JS dependence or content parity risk
- do not render every page in v1

## 7. Auth and tenancy
### 7.1 Auth recommendation
Use a managed IdP for production v1:
- `WorkOS` or `Auth0`

Use Google Workspace login if your internal team already operates there.

### 7.2 Local auth model
Even with managed auth, persist:
- `users`
- `workspaces`
- `workspace_memberships`

The IdP handles authentication. The application handles authorization and role mapping.

### 7.3 Dev shortcut
For local-only early development, a dev auth bypass can exist behind environment flags, but this should not be the production model.

## 8. API style
Use:
- `REST`
- JSON-only responses
- synchronous reads
- asynchronous writes for long-running operations

Why:
- the internal UI needs predictable task-oriented endpoints
- the system already relies on read models and async workflows

Do not use GraphQL in v1.

## 9. Observability
Use:
- `Sentry` for error tracking
- `OpenTelemetry` for tracing
- `Prometheus-compatible metrics`
- `Grafana` or Grafana Cloud
- structured JSON logs

Minimum metrics:
- audit duration by stage
- queue depth by queue
- worker success/failure rate
- render success/failure rate
- prompt-run success/failure rate by engine
- citation extraction confidence
- score generation latency
- recommendation generation latency

## 10. Deployment topology
### 10.1 Recommended production topology
- `api container`
- `general-worker container`
- `prompt-worker container`
- `render-worker container`
- `scheduler container`
- managed `PostgreSQL`
- managed `Redis`
- managed `S3`

### 10.2 Hosting recommendation
- `AWS ECS/Fargate + RDS + ElastiCache + S3`

Why:
- long-running workers and Playwright are a poor fit for serverless-first platforms
- containerized workers are easier to reason about

Lower-ops prototype alternatives like Railway or Render can work for a prototype, but Playwright and heavy jobs usually become the first pain point.

## 11. Local development setup
Use:
- `uv` for dependency management
- `Docker Compose` for Postgres, Redis, MinIO
- API and workers running locally against those services
- Playwright installed in the render-worker environment
- `.env.local` for dev config

Create dev seed data for:
- one workspace
- one admin user
- one project
- one tracked domain
- base engine definitions

## 12. Foundation checklist
### Phase 0: stack lock
- choose Python 3.13
- choose FastAPI, SQLAlchemy 2, Alembic, Celery, Redis, Postgres, S3, Playwright
- choose auth provider
- choose deployment target

### Phase 1: repo bootstrap
- create backend repo structure
- define modules to match bounded contexts
- set up `uv`
- define config/settings module
- add linting, formatting, type checking
- set up local Docker Compose

### Phase 2: persistence foundation
- provision Postgres locally and in cloud
- set up Alembic
- define SQLAlchemy base/session patterns
- implement artifact metadata conventions

### Phase 3: queue foundation
- wire Celery to Redis
- define queue names and routing
- create worker entrypoints
- implement idempotency and retries
- implement heartbeat/stale-job reclamation

### Phase 4: storage foundation
- connect S3/MinIO abstraction
- define artifact keys
- define artifact retention categories
- add checksum handling

### Phase 5: render foundation
- stand up Playwright in dedicated runtime
- define render policy flags
- verify browser/runtime dependencies in containers

### Phase 6: auth and tenancy foundation
- integrate IdP
- map IdP users to local users/workspaces
- implement role middleware
- implement workspace access checks
- add audit logging

### Phase 7: observability foundation
- integrate Sentry
- add OpenTelemetry
- emit metrics
- create initial dashboards

### Phase 8: CI/CD foundation
- tests, lint, typing, migrations in CI
- staging and production environments
- container builds for API and workers
- deployment pipeline
- migration rollout process

## 13. Foundation exit state
After foundation is complete, the project should have:
- a running API
- a running worker system
- a durable database
- artifact storage
- auth
- observability
- a render-capable runtime

That is the minimum stable base before Audit Engine implementation.
