# Implementation Roadmap V1

## 1. Goal
Move from planning to a product that can first audit sites technically/content-wise, then measure AI visibility, then recommend prioritized improvements.

This roadmap intentionally does not skip steps.

## 2. Delivery principle
Do not start with:
- frontend
- all engines at once
- predictive ML
- generic dashboards

Start with:
1. foundation
2. config domain
3. audit orchestration
4. crawl and feature pipeline
5. initial scoring
6. one engine adapter
7. optimization engine
8. thin internal UI

## 3. Phases
### Phase 0: delivery framing
Goal:
- lock scope and execution order

Deliverables:
- architecture doc
- stack decision
- schema spec
- API contract
- roadmap
- first usable MVP definition

Exit criteria:
- engineering can estimate and begin foundation work without ambiguity

### Phase 1: foundation and platform setup
Goal:
- create the backend skeleton and operating environment

Work:
- choose stack and hosting
- bootstrap repository structure
- configure environments and settings
- provision Postgres, Redis, object storage
- set up secrets handling
- define auth model and workspace/role model
- establish logging, metrics, tracing
- add migrations
- define artifact storage conventions

Exit criteria:
- app boots locally and in target environment
- migrations run
- queue system runs
- auth/tenancy skeleton exists

### Phase 2: project control domain
Goal:
- make the system configurable

Work:
- implement workspaces, members, roles
- implement projects
- implement tracked domains and competitors
- implement prompt libraries, clusters, and prompts
- implement audit profiles and schedules
- implement engine config references

Exit criteria:
- an internal user can configure a project end-to-end

### Phase 3: audit orchestration
Goal:
- create the durable audit workflow backbone

Work:
- implement `audit_runs`
- implement stage checkpointing
- implement job execution tracking
- implement audit status timeline
- implement idempotent launch/cancel/retry semantics
- implement async polling semantics

Exit criteria:
- a user can launch an audit and observe stage progression

### Phase 4: discovery and crawl pipeline
Goal:
- collect real site evidence

Work:
- robots parser
- sitemap fetcher/parser
- page inventory
- crawl target prioritization
- raw HTML fetching
- redirect/canonical capture
- artifact persistence
- basic failure handling and warnings

Exit criteria:
- an audit can discover a site and persist crawl evidence for key pages

### Phase 5: rendering and page intelligence
Goal:
- turn crawled pages into usable features

Work:
- selective rendering for JS-heavy pages
- content parity checks
- title/meta/heading/body extraction
- schema extraction
- answer-first and extractability features
- accessibility and freshness features
- initial page issue detection

Exit criteria:
- the system can produce page-level findings and initial eligibility/extractability scores

### Phase 6: scoring v1 without prompt observation
Goal:
- make the product useful before engine integrations

Work:
- implement raw checks to normalized features pipeline
- implement `eligibility` and `extractability`
- implement light `authority` and `momentum` placeholders if needed
- implement scorecard read models
- implement markdown and JSON exports

Exit criteria:
- a user can run a technical/content audit on a site and get:
  - page-level issues
  - scorecard
  - exportable report

This is the first genuinely usable milestone.

### Phase 7: prompt observation engine
Goal:
- measure real AI/search visibility

Work:
- implement engine adapter contract
- implement one engine adapter first
- implement prompt-run orchestration
- implement repeated-run policy
- implement citation extraction and normalization
- implement competitor outcome tracking
- implement prompt artifacts and drill-downs

Exit criteria:
- a user can run prompts for one engine and see mention/citation outcomes tied to an audit

### Phase 8: full scoring and optimization engine
Goal:
- connect observations to ranked actions

Work:
- implement `visibility` scoring
- implement engine-specific composite scores
- implement issue detection across technical, content, and prompt evidence
- implement opportunity mapping
- implement recommendation rules
- implement impact estimation
- implement validation plans

Exit criteria:
- audit outputs ranked recommendations with evidence and expected validation steps

### Phase 9: internal product shell
Goal:
- make the system operable without direct engineering support

Work:
- project setup UI
- audit launch/status UI
- scorecard UI
- page issue drill-down
- recommendation board
- export controls

Exit criteria:
- an internal operator can configure, run, inspect, and export audits without engineering help

### Phase 10: hardening
Goal:
- move from prototype to reliable internal tool

Work:
- retries and dead-letter hardening
- observability improvements
- artifact retention controls
- re-run comparisons
- performance tuning
- auth and tenancy validation
- backup/recovery procedures

Exit criteria:
- the team can run repeated audits across multiple projects reliably

## 4. MVP definitions
### First usable MVP
Includes:
- project creation
- domain input
- competitor input
- prompt library input
- audit launch
- discovery/crawl
- page feature extraction
- eligibility and extractability scoring
- page issue inventory
- markdown/JSON export

This version can already help improve sites, even before prompt visibility.

### First AI-visibility MVP
Adds:
- one engine adapter
- prompt runs
- citation extraction
- visibility score
- recommendation ranking informed by prompt evidence

## 5. Recommended implementation order by engineering stream
### Stream 1: platform foundation
- repo
- environments
- infra
- auth
- observability

### Stream 2: data and orchestration
- schema
- migrations
- audit runs
- jobs
- checkpoints

### Stream 3: crawl and intelligence
- robots
- sitemaps
- fetch
- render
- page features

### Stream 4: scoring and optimization
- feature normalization
- scoring
- issue detection
- recommendations

### Stream 5: prompt observation
- adapter contract
- first engine adapter
- citation normalization

### Stream 6: internal shell
- read APIs
- thin UI
- exports

## 6. What to build first
If there is only one engineer or a very small team, the practical sequence is:

1. foundation
2. schema and migrations
3. project control APIs
4. audit orchestration
5. discovery/crawl
6. page intelligence
7. initial scoring
8. report export
9. one engine adapter
10. optimization engine
11. internal UI

## 7. Stop conditions
Do not move to the next major phase until the current one has:
- durable data model support
- basic observability
- retry/error handling at the right boundary
- clear exit criteria met

This prevents building a shiny shell on top of unstable backend plumbing.
