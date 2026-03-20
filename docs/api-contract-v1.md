# API Contract V1

## 1. API style
Use a single internal `control-plane API`.

Principles:
- version all routes under `/v1`
- JSON only
- all resources are workspace-scoped
- command endpoints mutate state or launch work
- read endpoints return pre-aggregated read models
- score-bearing responses include version metadata

## 2. Command/read split
### Command endpoints
Use for:
- create/update projects
- manage domains and competitors
- manage prompt libraries
- manage audit profiles
- launch/cancel/retry audits
- update recommendation workflow state
- trigger exports

These are asynchronous by default for long-running actions.

### Read endpoints
Use for:
- audit status
- scorecards
- page issues
- prompt-cluster performance
- recommendation boards
- competitor gaps
- trends
- prompt-run evidence

The UI should primarily use read endpoints backed by read models.

## 3. Endpoint groups
### Identity and access
- `GET /v1/me`
- `GET /v1/workspaces`
- `GET /v1/workspaces/:workspaceId/members`
- `POST /v1/workspaces/:workspaceId/members`
- `PATCH /v1/workspaces/:workspaceId/members/:memberId`
- `GET /v1/workspaces/:workspaceId/roles`

### Projects
- `GET /v1/projects`
- `POST /v1/projects`
- `GET /v1/projects/:projectId`
- `PATCH /v1/projects/:projectId`
- `GET /v1/projects/:projectId/settings`
- `PATCH /v1/projects/:projectId/settings`

### Domains and competitors
- `GET /v1/projects/:projectId/domains`
- `POST /v1/projects/:projectId/domains`
- `PATCH /v1/domains/:domainId`
- `GET /v1/projects/:projectId/competitors`
- `POST /v1/projects/:projectId/competitors`
- `DELETE /v1/competitors/:competitorId`

### Prompt libraries
- `GET /v1/projects/:projectId/prompt-libraries`
- `POST /v1/projects/:projectId/prompt-libraries`
- `GET /v1/prompt-libraries/:libraryId`
- `PATCH /v1/prompt-libraries/:libraryId`
- `POST /v1/prompt-libraries/:libraryId/prompts`
- `PATCH /v1/prompts/:promptId`
- `POST /v1/prompt-libraries/:libraryId/import`

### Audit profiles
- `GET /v1/projects/:projectId/audit-profiles`
- `POST /v1/projects/:projectId/audit-profiles`
- `GET /v1/audit-profiles/:profileId`
- `PATCH /v1/audit-profiles/:profileId`

### Audits
- `GET /v1/projects/:projectId/audits`
- `POST /v1/projects/:projectId/audits`
- `GET /v1/audits/:auditId`
- `POST /v1/audits/:auditId/cancel`
- `POST /v1/audits/:auditId/retry`
- `GET /v1/audits/:auditId/timeline`
- `GET /v1/audits/:auditId/stages`

### Audit result views
- `GET /v1/audits/:auditId/scorecard`
- `GET /v1/audits/:auditId/engines`
- `GET /v1/audits/:auditId/prompt-clusters`
- `GET /v1/audits/:auditId/pages`
- `GET /v1/audits/:auditId/issues`
- `GET /v1/audits/:auditId/recommendations`
- `GET /v1/audits/:auditId/competitors`
- `GET /v1/audits/:auditId/trends`

### Prompt observations
- `GET /v1/audits/:auditId/prompt-runs`
- `GET /v1/prompt-runs/:promptRunId`
- `GET /v1/prompt-runs/:promptRunId/citations`
- `GET /v1/prompt-runs/:promptRunId/artifacts`

### Pages
- `GET /v1/pages/:pageId`
- `GET /v1/pages/:pageId/features`
- `GET /v1/pages/:pageId/issues`
- `GET /v1/pages/:pageId/recommendations`
- `GET /v1/pages/:pageId/snapshots`

### Optimization
- `GET /v1/audits/:auditId/opportunities`
- `GET /v1/recommendations/:recommendationId`
- `POST /v1/recommendations/:recommendationId/dismiss`
- `POST /v1/recommendations/:recommendationId/mark-in-progress`
- `POST /v1/recommendations/:recommendationId/mark-done`
- `GET /v1/recommendations/:recommendationId/validation-plan`

### Reports and exports
- `POST /v1/audits/:auditId/exports`
- `GET /v1/exports/:exportId`
- `GET /v1/exports/:exportId/download`
- `POST /v1/projects/:projectId/reports/compare`

## 4. Request conventions
Command requests should include:
- top-level resource fields
- optional `idempotency_key`
- optional `actor_note`

Read requests should support:
- cursor pagination where relevant
- filter params
- sort params

## 5. Response conventions
### 5.1 Command response shape
Long-running commands should return:
- `id`
- `type`
- `status`
- `submitted_at`
- `submitted_by`
- `workspace_id`
- `resource_id`
- `next_poll_url`

### 5.2 Read response envelope
Read responses should return:
- `data`
- `meta`
- `links`

`meta` should include:
- `as_of`
- `workspace_id`
- `project_id` when relevant
- `audit_id` when relevant
- `data_version`
- `scoring_model_version`
- `recommendation_rule_version` where relevant
- pagination info where relevant

### 5.3 Drill-down resources
For pages, prompt runs, and recommendations, responses should expose:
- `summary`
- `evidence`
- `related_entities`
- `links`

## 6. Async semantics
Use async workflows for:
- audit launch
- audit retry
- export generation
- heavy imports
- comparison report generation

### Job statuses
- `queued`
- `running`
- `succeeded`
- `partial_succeeded`
- `failed`
- `cancel_requested`
- `cancelled`

### Audit statuses
- `created`
- `planning`
- `discovering`
- `crawling`
- `rendering`
- `extracting_features`
- `running_prompts`
- `scoring`
- `generating_optimization`
- `materializing_reports`
- `completed`
- `partial_completed`
- `failed`
- `cancelled`

Rules:
- commands return immediately
- poll the resource for truth
- retries create new execution records
- support idempotency keys for accidental duplicate submissions

## 7. Pagination, sorting, filtering
All list endpoints should support:
- `cursor`
- `limit`
- `sort`
- `order`
- `filter`

Use cursor pagination for evidence and trend data.

Minimum filter support:
- `project_id`
- `audit_id`
- `engine`
- `locale`
- `severity`
- `status`
- `prompt_cluster`
- `page_type`
- `recommendation_state`
- `competitor_domain`

Predictable sort keys only. Do not allow arbitrary sort fields in v1.

Examples:
- audits: `created_at`, `status`
- recommendations: `priority_score`, `expected_impact`, `created_at`
- pages: `issue_count`, `extractability_score`, `visibility_delta`
- prompt runs: `created_at`, `prompt_cluster`, `engine`

## 8. Error model
Error response shape:
- `error.code`
- `error.message`
- `error.details`
- `error.request_id`
- `error.retryable`

Suggested error classes:
- `unauthorized`
- `forbidden`
- `not_found`
- `validation_error`
- `conflict`
- `rate_limited`
- `precondition_failed`
- `job_in_progress`
- `dependency_failure`
- `provider_error`
- `internal_error`

Rules:
- validation errors include field-level details
- provider failures should appear as scoped failures, not generic 500s
- partial audit failures should show in audit warnings and stage state
- never leak provider internals or secrets

## 9. Auth and tenancy rules
Primary tenancy boundary: `workspace`

Roles:
- `workspace_admin`
- `operator`
- `analyst`
- `viewer`

Permissions:
- admins: full config, membership, schedules, credentials
- operators: manage project settings, audits, exports, recommendation states
- analysts: launch audits, inspect results, manage recommendation states
- viewers: read-only

Hard rules:
- every query must be workspace-scoped on the server side
- never trust project ids without ownership enforcement
- artifact downloads must use short-lived signed URLs
- provider credentials must never be returned by normal APIs
- launches, retries, cancels, exports, and recommendation state changes must create audit-log events

## 10. Read-model strategy
Use derived read models for the UI:
- `project_overview_view`
- `audit_status_view`
- `audit_scorecard_view`
- `engine_visibility_view`
- `prompt_cluster_performance_view`
- `page_issue_view`
- `recommendation_board_view`
- `competitor_gap_view`
- `trend_summary_view`

Rules:
- source of truth remains normalized tables plus artifacts
- read models are disposable and refreshable
- refresh them at the end of major audit stages, not only at final completion
