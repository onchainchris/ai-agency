# Backend V1 Design: AI SEO Audit + Optimization Platform

## 1. Purpose
This document defines the v1 backend architecture for an internal AI SEO platform with two core capabilities:

- `Audit Engine`: measures whether a site is accessible, understandable, and visible across AI-driven search/retrieval surfaces.
- `Optimization Engine`: turns audit evidence into prioritized recommendations and validation plans.

The frontend is intentionally thin. Backend correctness, reproducibility, and observability are the primary design goals.

## 2. Product Goals
The backend must support these product outcomes:

- Audit a target domain and competitor set against a prompt library.
- Measure `eligibility`, `extractability`, `visibility`, `authority`, and `momentum`.
- Produce engine-specific and overall AI SEO scorecards.
- Generate evidence-backed recommendations with expected impact, effort, and validation plans.
- Track changes across repeated audits without breaking historical comparability.

## 3. Design Principles
- `Deterministic first`: core scoring and recommendations come from explicit rules and formulas, not opaque LLM reasoning.
- `Evidence preservation`: raw artifacts and normalized evidence must be stored so every score can be explained later.
- `Version everything`: scoring, recommendation rules, and extraction logic must be versioned.
- `Backend-first`: the UI consumes read models and never reconstructs business logic from raw tables.
- `Asynchronous by default`: crawling, rendering, prompt execution, scoring, and reporting run through queues.
- `Partial results are acceptable`: one provider failure must not invalidate the entire audit if enough evidence exists elsewhere.

## 4. Architecture Style
V1 should use a `modular monolith + asynchronous workers`.

Why:
- domain complexity is high, but deployment complexity should stay low in v1
- most boundaries are logical, not yet operational
- the heaviest workloads can be isolated through worker pools without splitting services
- future extraction into services remains possible if modules and data contracts are kept clean

## 5. Runtime Topology
### 5.1 Core infrastructure
- `PostgreSQL`: system of record for config, observations, features, scores, recommendations, and snapshots
- `Redis`: queues, distributed locks, rate-limit buckets, short-lived caches
- `Object storage`: raw HTML, rendered DOMs, screenshots, prompt response artifacts, report bundles

### 5.2 Runtime processes
- `API application`
  - internal control-plane API
  - auth and authorization
  - read APIs over materialized views and read models
- `Worker runtime`
  - discovery workers
  - crawl workers
  - render workers
  - feature workers
  - prompt workers
  - score workers
  - optimization workers
  - report workers
  - maintenance workers

## 6. Bounded Contexts
### 6.1 Project Control
Owns configuration and tenancy.

Responsibilities:
- workspaces and membership
- projects
- tracked domains
- competitor domains
- locales
- prompt libraries and prompt clusters
- audit profiles
- schedules
- engine config references

### 6.2 Audit Engine
Owns the collection and normalization of evidence.

Responsibilities:
- robots and sitemap discovery
- crawl policy resolution
- page fetching
- selective rendering
- page feature extraction
- prompt execution
- citation and mention normalization
- score computation

### 6.3 Optimization Engine
Owns diagnosis and prescription.

Responsibilities:
- issue detection
- opportunity mapping
- recommendation generation
- impact estimation
- validation planning

### 6.4 Reporting and Analytics
Owns read models and longitudinal analysis.

Responsibilities:
- trend snapshots
- benchmark snapshots
- report exports
- materialized read models for internal UI

### 6.5 Platform Operations
Owns operational infrastructure.

Responsibilities:
- queues and orchestration
- retries and dead-letter handling
- heartbeats and stale job reclamation
- artifact retention
- secrets handling
- rate limiting
- observability

## 7. Core Engines
## 7.1 Audit Engine
The Audit Engine answers:
- Can AI/search systems access this site?
- Can they understand and extract useful passages from it?
- Does the site actually appear or get cited for relevant prompts?

Modules:

### 7.1.1 Discovery Module
- fetch and parse `robots.txt`
- evaluate directives for `OAI-SearchBot`, `Claude-SearchBot`, `Claude-User`, `Googlebot`, `Bingbot`
- fetch sitemap indexes and sitemaps
- discover initial page inventory
- prioritize crawl targets

Outputs:
- crawl policy snapshot
- page inventory
- initial crawl plan

### 7.1.2 Crawl and Render Module
- fetch raw HTML
- capture headers, status code, redirect chain, canonical target
- selectively render JS-heavy pages
- compare raw vs rendered content parity
- persist snapshots and artifacts

Outputs:
- page fetch records
- render fetch records
- raw and rendered snapshots

### 7.1.3 Page Intelligence Module
- extract title, meta description, headings, body text
- extract lists, tables, FAQ blocks, dates, authors, org references
- parse structured data/schema
- compute answer-first and extractability features
- compute accessibility and agent-compatibility features

Outputs:
- normalized page features
- eligibility checks
- extractability features
- freshness and trust features

### 7.1.4 Engine Observation Module
- execute prompts against configured engines/adapters
- run repeated attempts for high-variance prompts
- capture raw responses
- normalize mentions and citations
- detect competitor wins

Outputs:
- prompt runs
- citations
- mentions
- prompt visibility features

### 7.1.5 Scoring Module
- transform raw checks into normalized features
- compute component scores
- compute engine-specific scorecards
- compute overall AI SEO score

Outputs:
- page scores
- domain scores
- engine scores
- prompt-cluster scores

### 7.1.6 Audit Aggregation Module
- materialize audit-level read models
- produce scorecards, issue inventories, and prompt summaries
- snapshot trend baseline

## 7.2 Optimization Engine
The Optimization Engine answers:
- What is blocking performance?
- What should be changed?
- Which engines, prompts, and pages will benefit?
- How should success be validated?

Modules:

### 7.2.1 Issue Detection Module
Detects:
- crawler/index blockers
- snippet suppression
- weak answer-first structure
- stale content
- low evidence or weak trust signals
- wrong cited URL
- missing prompt coverage
- competitor-owned prompt clusters

### 7.2.2 Opportunity Mapping Module
Maps issues to:
- engines
- prompt clusters
- target pages
- missing pages
- competitor-winning pages
- business importance

### 7.2.3 Recommendation Rules Engine
Maps detected issue patterns to action templates.

Recommendation categories:
- technical crawl/index fix
- snippet eligibility fix
- answer-first rewrite
- structure enhancement
- trust/evidence enhancement
- freshness update
- net-new content creation
- competitor defense page
- internal linking improvement

### 7.2.4 Impact Estimation Module
Ranks recommendations using a heuristic formula.

Suggested formula:

`priority_score = expected_impact * confidence * business_importance / effort`

### 7.2.5 Validation Planning Module
Each recommendation must include:
- validation metric
- baseline
- expected check window
- success threshold
- dependent audit scopes

Example validation windows:
- immediate: robots, canonical, noindex, sitemap checks
- short-latency: page extractability improvements
- slow-latency: citation and visibility changes over weeks

## 8. Data Architecture
## 8.1 Source of truth
PostgreSQL holds structured truth. Object storage holds heavy immutable artifacts.

### 8.1.1 Store in PostgreSQL
- project config
- normalized observations
- feature vectors
- scores
- recommendations
- trend snapshots
- artifact metadata and URIs

### 8.1.2 Store in object storage
- raw HTML
- rendered HTML
- screenshots
- raw provider responses
- extracted text blobs
- large sitemap payloads if retained
- report bundles

Design rules:
- artifacts use deterministic keys
- artifacts are checksumed
- duplicate identical artifacts should be deduplicable
- large blobs do not live in transactional tables

## 8.2 Schema groups
### 8.2.1 Project Control
- `workspaces`
- `users`
- `workspace_memberships`
- `projects`
- `tracked_domains`
- `competitor_domains`
- `locales`
- `engines`
- `engine_configs`
- `audit_profiles`
- `prompt_libraries`
- `prompt_clusters`
- `prompts`
- `project_prompt_bindings`
- `schedules`

### 8.2.2 Audit run orchestration
- `audit_runs`
- `audit_run_engines`
- `audit_run_locales`
- `audit_run_status_events`
- `audit_stage_checkpoints`
- `job_executions`
- `run_warnings`

### 8.2.3 Site discovery and crawl
- `crawl_runs`
- `crawl_targets`
- `robots_snapshots`
- `sitemap_snapshots`
- `sitemap_urls`
- `page_inventory`
- `page_crawl_decisions`
- `page_fetches`
- `render_fetches`
- `redirect_chains`
- `canonical_mappings`

### 8.2.4 Page intelligence
- `page_snapshots`
- `page_artifacts`
- `page_features`
- `eligibility_checks`
- `extractability_features`
- `freshness_features`
- `schema_entities`
- `accessibility_features`
- `authority_features`

### 8.2.5 Prompt observation
- `prompt_runs`
- `prompt_run_attempts`
- `prompt_run_artifacts`
- `mentions`
- `citations`
- `citation_domains`
- `prompt_visibility_features`
- `competitor_prompt_outcomes`

### 8.2.6 Derived scoring
- `page_scores`
- `domain_scores`
- `engine_scores`
- `prompt_cluster_scores`
- `scoring_model_versions`

### 8.2.7 Optimization
- `issues`
- `issue_targets`
- `opportunities`
- `recommendations`
- `recommendation_targets`
- `impact_estimates`
- `validation_plans`
- `recommendation_rule_versions`

### 8.2.8 Reporting and analytics
- `trend_snapshots`
- `benchmark_snapshots`
- `report_exports`
- `materialized_views_registry`

## 8.3 Reproducibility rule
Audit evidence must be immutable with respect to the run.

At audit creation time, freeze:
- prompt set
- competitor set
- locale set
- enabled engines
- audit profile
- scoring model version
- recommendation rule version
- validation policy version

Historical results must never silently change because live config changed later.

## 9. Queue and Worker Design
## 9.1 Queue families
- `discovery`
- `crawl`
- `render`
- `feature_extraction`
- `prompt_execution`
- `scoring`
- `optimization`
- `reporting`
- `maintenance`

## 9.2 Job contract
Each job should carry:
- `job_type`
- `audit_run_id`
- target entity identifier such as `page_id` or `prompt_id`
- `idempotency_key`
- `priority`
- retry count
- stage dependency metadata
- attempt timestamps

Rules:
- jobs must be idempotent
- heavy jobs must heartbeat
- stage transitions are checkpoint-driven, not inferred from queue emptiness
- failed jobs move to dead-letter after bounded retries

## 9.3 Worker pools
### discovery-workers
- robots fetch/parse
- sitemap fetch/parse
- crawl seeding

### crawl-workers
- raw page fetch
- status/headers capture
- redirect/canonical normalization

### render-workers
- selective JS rendering
- rendered snapshot capture
- screenshot capture if needed

### feature-workers
- feature extraction
- structured data parsing
- eligibility/extractability/accessibility/freshness computation

### prompt-workers
- prompt execution via engine adapters
- repeated attempts
- citation and mention normalization

### score-workers
- feature normalization
- component score calculation
- engine and overall score aggregation

### optimization-workers
- issue detection
- opportunity creation
- recommendation generation
- impact estimation
- validation plan generation

### report-workers
- report export generation
- read model/materialized view refresh
- trend snapshot generation

### maintenance-workers
- retention cleanup
- stale run reconciliation
- aggregate rebuilds

## 10. Audit State Machine
Recommended audit states:
1. `created`
2. `planning`
3. `discovering`
4. `crawling`
5. `rendering`
6. `extracting_features`
7. `running_prompts`
8. `scoring`
9. `generating_optimization`
10. `materializing_reports`
11. `completed`
12. `partial_completed`
13. `failed`
14. `cancelled`

### 10.1 Stage progression
Each stage advances only when required jobs have reached terminal state and a checkpoint has been written.

### 10.2 Stage responsibilities
`planning`
- snapshot config and versions

`discovering`
- evaluate crawler directives
- fetch sitemaps
- create page inventory

`crawling`
- fetch priority pages
- persist raw evidence

`rendering`
- selectively render flagged pages

`extracting_features`
- compute page features and checks

`running_prompts`
- execute prompt runs by engine and locale
- repeat selected prompts for variance control

`scoring`
- compute component and composite scores

`generating_optimization`
- generate issues, opportunities, recommendations, impact, validation plans

`materializing_reports`
- refresh read models
- generate exports
- capture trend snapshots

### 10.3 Failure model
- allow `partial_completed` audits when minimum viable evidence exists
- provider-specific prompt failures should degrade scope, not erase the audit
- mark the full audit `failed` only when prerequisite stages fail broadly enough to invalidate outputs

## 11. API Design
Use a single `internal control-plane API`. All write operations are task-oriented. All read operations are backed by read models.

## 11.1 Identity and Access
- `GET /me`
- `GET /workspaces`
- `GET /workspaces/:id/members`
- `POST /workspaces/:id/members`
- `PATCH /workspaces/:id/members/:memberId`
- `GET /workspaces/:id/roles`

## 11.2 Projects
- `GET /projects`
- `POST /projects`
- `GET /projects/:id`
- `PATCH /projects/:id`
- `GET /projects/:id/settings`
- `PATCH /projects/:id/settings`

## 11.3 Domains and Competitors
- `GET /projects/:id/domains`
- `POST /projects/:id/domains`
- `PATCH /domains/:id`
- `GET /projects/:id/competitors`
- `POST /projects/:id/competitors`
- `DELETE /competitors/:id`

## 11.4 Prompt Libraries
- `GET /projects/:id/prompt-libraries`
- `POST /projects/:id/prompt-libraries`
- `GET /prompt-libraries/:id`
- `PATCH /prompt-libraries/:id`
- `POST /prompt-libraries/:id/prompts`
- `PATCH /prompts/:id`
- `POST /prompt-libraries/:id/import`

## 11.5 Audit Profiles
- `GET /projects/:id/audit-profiles`
- `POST /projects/:id/audit-profiles`
- `GET /audit-profiles/:id`
- `PATCH /audit-profiles/:id`

## 11.6 Audits
- `GET /projects/:id/audits`
- `POST /projects/:id/audits`
- `GET /audits/:id`
- `POST /audits/:id/cancel`
- `POST /audits/:id/retry`
- `GET /audits/:id/timeline`
- `GET /audits/:id/stages`

## 11.7 Audit Results
- `GET /audits/:id/scorecard`
- `GET /audits/:id/engines`
- `GET /audits/:id/prompt-clusters`
- `GET /audits/:id/pages`
- `GET /audits/:id/issues`
- `GET /audits/:id/recommendations`
- `GET /audits/:id/competitors`
- `GET /audits/:id/trends`

## 11.8 Prompt Observations
- `GET /audits/:id/prompt-runs`
- `GET /prompt-runs/:id`
- `GET /prompt-runs/:id/citations`
- `GET /prompt-runs/:id/artifacts`

## 11.9 Pages
- `GET /pages/:id`
- `GET /pages/:id/features`
- `GET /pages/:id/issues`
- `GET /pages/:id/recommendations`
- `GET /pages/:id/snapshots`

## 11.10 Optimization
- `GET /audits/:id/opportunities`
- `GET /recommendations/:id`
- `POST /recommendations/:id/dismiss`
- `POST /recommendations/:id/mark-in-progress`
- `POST /recommendations/:id/mark-done`
- `GET /recommendations/:id/validation-plan`

## 11.11 Reports and Exports
- `POST /audits/:id/exports`
- `GET /exports/:id`
- `GET /exports/:id/download`
- `POST /projects/:id/reports/compare`

## 11.12 API response conventions
All asynchronous write responses return:
- `id`
- `status`
- `submitted_at`
- `submitted_by`
- `next_poll_url`

All score-bearing read responses should include:
- `as_of`
- `data_version`
- `scoring_model_version`
- `recommendation_rule_version` where relevant

List endpoints should support:
- `cursor`
- `limit`
- `sort`
- `filter`

## 12. Read Models
The UI should consume read models, not raw domain tables.

Recommended read models:
- `project_overview_view`
- `audit_status_view`
- `audit_scorecard_view`
- `engine_visibility_view`
- `prompt_cluster_performance_view`
- `page_issue_view`
- `recommendation_board_view`
- `competitor_gap_view`
- `trend_summary_view`

Materialization rules:
- recompute at the end of each audit stage where useful
- maintain current and historical variants
- treat views as disposable and fully derivable from source tables plus artifacts

## 13. Scoring Architecture
## 13.1 Scoring layers
Use a layered scoring pipeline:

1. `raw checks`
2. `normalized features`
3. `component scores`
4. `engine scores`
5. `overall score`

Examples of raw checks:
- crawler allowed
- sitemap present
- `noindex` present
- citation yes/no
- citation order
- answer-first intro present
- FAQ block present
- freshness age
- competitor citation win

## 13.2 Component scores
- `eligibility`
- `extractability`
- `visibility`
- `authority`
- `momentum`

## 13.3 Engine-specific composites
Engine scores use different weights:
- OpenAI and Anthropic: emphasize crawler access, citation behavior, and retrieval eligibility
- Google AI: emphasize indexing, standard SEO foundations, snippet eligibility
- Bing/Copilot: emphasize freshness, discovery, and indexing speed

## 13.4 Score record requirements
Every derived score record must store:
- feature inputs or feature references
- formula version
- timestamp
- source audit run

## 14. Engine Adapter Contract
Adapters must normalize observations only. They must not compute business scores or recommendations.

Adapter input:
- prompt
- locale
- execution policy
- engine config
- audit context

Adapter output:
- raw result artifact URI
- normalized answer text
- normalized citations
- normalized mentions
- extraction confidence
- execution metadata
- adapter diagnostics

Normalized citation fields should include:
- cited domain
- cited URL
- citation order
- citation type if inferable
- confidence

Diagnostics should include:
- run latency
- parser confidence
- retry count
- failure reason if any

## 15. Recommendation Architecture
Use a deterministic-first pipeline:

1. `issue detection`
2. `opportunity mapping`
3. `rule matching`
4. `impact estimation`
5. `validation planning`

## 15.1 Recommendation object
Each recommendation should include:
- recommendation type
- summary
- why it matters
- target pages
- affected engines
- affected prompt clusters
- expected impact
- confidence
- effort estimate
- evidence references
- validation plan reference

## 15.2 LLM usage boundary
If an LLM is used in v1, it should only:
- rewrite recommendation text for readability
- summarize evidence
- optionally help explain content gaps

It should not decide the core recommendation set.

## 16. Validation and Trend Tracking
### 16.1 Validation plans
Every recommendation must carry:
- validation metric
- baseline values
- check window
- success threshold
- dependent scopes

### 16.2 Trend snapshots
Trend snapshots should be materialized and immutable per audit run and version set.

Minimum grains:
- project
- engine
- prompt cluster
- page

Each snapshot should include:
- current scores
- prior deltas
- prompts gained/lost
- citations gained/lost
- changed pages
- changed competitors
- version metadata

## 17. Auth and Tenancy
Primary tenancy boundary: `workspace`

Recommended roles:
- `workspace_admin`
- `analyst`
- `operator`
- `viewer`

Permissions:
- admins and operators can mutate settings, credentials, and schedules
- analysts can launch audits and manage recommendation state
- viewers are read-only

Security requirements:
- workspace-scoped query enforcement
- short-lived signed URLs for artifact downloads
- audit log for launches, retries, exports, and recommendation state changes
- provider credentials visible/editable only to admins/operators

## 18. Operational Observability
Track:
- audit duration by stage
- queue depth by worker family
- crawl success/failure rate
- render success/failure rate
- prompt success/failure by engine
- citation extraction confidence distribution
- feature extraction completeness rate
- score generation latency
- recommendation generation latency
- recommendation coverage rate
- rule hit frequency
- model/version skew
- recomputation counts

At the audit-run level, retain enough context to explain:
- why a score was produced
- which rules generated a recommendation
- which features contributed most

## 19. Failure Handling and Recovery
- retries should be stage-local and exponential
- repeated provider failures go to a dead-letter queue
- stalled jobs are reclaimed through heartbeat monitoring
- report generation should never block core audit completion
- partial results should remain queryable and exportable with visible warnings

## 20. Scaling Notes
Likely high-growth tables:
- `page_fetches`
- `page_snapshots`
- `prompt_runs`
- `prompt_run_attempts`
- `citations`
- `trend_snapshots`

Partition when needed by time and/or project.

Likely hot indexes:
- `(audit_run_id, stage)`
- `(project_id, created_at)`
- `(page_id, audit_run_id)`
- `(prompt_run_id)`
- `(engine_id, prompt_id, created_at)`

## 21. V1 Scope
Ship in v1:
- project and prompt management
- crawl and render pipeline
- page feature extraction
- prompt observation
- layered scoring
- deterministic recommendations
- validation plans
- trend snapshots
- exports

Defer:
- autonomous content rewriting
- complex backlink intelligence
- public-facing polished frontend
- microservice decomposition
- predictive ML for uplift

## 22. Implementation Sequence
Recommended build order:

1. `Project Control + audit run orchestration`
2. `Discovery, crawl, and snapshot storage`
3. `Feature extraction and eligibility/extractability scoring`
4. `Prompt execution adapters and citation normalization`
5. `Engine and overall scoring`
6. `Optimization pipeline`
7. `Read models and exports`
8. `Trend tracking and operational hardening`

## 23. Non-Goals for V1
- perfect “AI rank” truth across all consumer surfaces
- autonomous content publication
- enterprise multi-region deployment complexity
- public self-serve onboarding

The v1 system is an internal operating platform for audit, diagnosis, and optimization, not a public SaaS shell.
