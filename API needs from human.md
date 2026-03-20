# API needs from human

No API keys are required to produce the architecture documents.

For future implementation, these are the likely external credentials and integrations to plan for:

## Likely required
- `OpenAI API key`
  - for future prompt execution and any OpenAI-backed observation workflows
- `Anthropic API key`
  - for future prompt execution and Claude-based observation workflows

## Likely useful
- `Google Search Console access`
  - not a standard API key request in the same way, but access will be useful for validation and trend comparison
- `Bing Webmaster Tools access`
  - useful for indexing, crawl, and discovery validation

## Optional depending on implementation choices
- `Google Cloud credentials`
  - if using Google services for storage, reporting, or search-related integrations
- `AWS credentials`
  - if using S3 or other AWS infrastructure
- `Rendering provider credentials`
  - only if the implementation uses a managed browser/rendering service rather than self-hosted Playwright
- `Authority/backlink data provider key`
  - only if we choose to enrich authority scoring with a third-party provider in v1 or v2

## Notes
- Free provider access may be enough for initial prototyping, but prompt observation at useful volume will usually require paid API capacity.
- For architecture work, no action is needed from you yet.
