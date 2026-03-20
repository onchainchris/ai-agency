# Implementation Package V1

This package moves the project from architecture into implementation planning.

Use these documents in order:

1. [Backend V1 Design](/Users/cristianalx/Projects/Ai%20Agency%20/docs/backend-v1-design.md)
   - system architecture, domain boundaries, workflow, scoring, recommendations
2. [Stack And Foundation V1](/Users/cristianalx/Projects/Ai%20Agency%20/docs/stack-and-foundation-v1.md)
   - concrete technology choices and environment setup plan
3. [Database Schema V1](/Users/cristianalx/Projects/Ai%20Agency%20/docs/database-schema-v1.md)
   - table-by-table schema specification
4. [API Contract V1](/Users/cristianalx/Projects/Ai%20Agency%20/docs/api-contract-v1.md)
   - endpoint groups, request/response rules, error model, async semantics
5. [Implementation Roadmap V1](/Users/cristianalx/Projects/Ai%20Agency%20/docs/implementation-roadmap-v1.md)
   - step-by-step path from zero to first usable MVP and then to AI visibility

## Current stage
The project is in `implementation planning`.

What is done:
- architecture
- backend runtime shape
- schema design
- API contract
- scoring and recommendation design
- phased roadmap

What is not done:
- repository bootstrap
- database migrations
- backend code
- workers
- adapters
- APIs
- UI

## First usable milestone
The first truly usable version is not the full AI visibility product. It is:

- project creation
- domain and competitor setup
- prompt library setup
- audit launch
- robots/sitemap/page crawl
- page feature extraction
- eligibility and extractability scoring
- page issue inventory
- markdown or JSON report export

That milestone is the first one that can already help improve websites.

After that, add:
- one engine adapter
- prompt runs
- citation extraction
- visibility scoring
- recommendation ranking influenced by prompt evidence

## Recommended next execution order
1. Lock the stack.
2. Bootstrap the repo and infrastructure.
3. Implement the core schema and migrations.
4. Implement project control and audit orchestration.
5. Implement discovery, crawl, and page intelligence.
6. Implement initial scoring and exports.
7. Implement one engine adapter.
8. Implement optimization engine.
9. Add the thin internal UI.
