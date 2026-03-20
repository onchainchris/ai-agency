# Database Schema V1

## 1. Global schema conventions
- use `uuid` primary keys across business tables
- use `timestamptz` for all timestamps
- use soft deletion only for mutable config entities
- keep audit evidence append-only and immutable
- every audit-derived table carries `audit_run_id`
- every versioned derived table carries `scoring_model_version_id` and/or `recommendation_rule_version_id` where relevant

General columns:
- `id`
- `created_at`
- `updated_at`
- `created_by`, `updated_by` where user-driven
- `status` as enum or constrained text

General rules:
- config entities are mutable
- run/evidence tables are immutable
- recommendation content is immutable per audit, but recommendation workflow state is mutable
- use compound uniqueness on audit-time tables to protect against retry duplication
- avoid using JSON for core query paths

## 2. Project Control tables
These are mutable configuration tables.

### `workspaces`
Purpose: tenancy boundary.

Important columns:
- `id`
- `name`
- `slug`
- `status`
- `default_locale_id`

Constraints:
- PK: `id`
- unique: `slug`

Indexes:
- unique on `slug`

### `users`
Purpose: internal user directory.

Important columns:
- `id`
- `email`
- `full_name`
- `status`
- `last_login_at`

Constraints:
- unique: `email`

Indexes:
- unique on `email`

### `workspace_memberships`
Purpose: user-to-workspace role mapping.

Important columns:
- `id`
- `workspace_id`
- `user_id`
- `role`
- `status`
- `joined_at`

Constraints:
- unique: `(workspace_id, user_id)`

Indexes:
- `(workspace_id, role)`
- `(user_id)`

### `projects`
Purpose: tracked business/account.

Important columns:
- `id`
- `workspace_id`
- `name`
- `slug`
- `status`
- `primary_domain_id`
- `description`

Constraints:
- unique: `(workspace_id, slug)`

Indexes:
- `(workspace_id, status)`
- unique `(workspace_id, slug)`

### `tracked_domains`
Purpose: domains owned by a project.

Important columns:
- `id`
- `project_id`
- `host`
- `scheme`
- `is_primary`
- `status`
- `normalized_domain`
- `notes`

Constraints:
- unique: `(project_id, normalized_domain)`
- optionally partial unique for one primary domain per project

Indexes:
- `(project_id)`
- unique `(project_id, normalized_domain)`

### `competitor_domains`
Purpose: competitor baselines.

Important columns:
- `id`
- `project_id`
- `normalized_domain`
- `display_name`
- `status`
- `priority`
- `notes`

Constraints:
- unique: `(project_id, normalized_domain)`

Indexes:
- `(project_id, priority)`

### `locales`
Purpose: supported market and locale definitions.

Important columns:
- `id`
- `code`
- `country_code`
- `language_code`
- `timezone`
- `is_active`

Constraints:
- unique: `code`

### `engines`
Purpose: supported AI/search surfaces.

Important columns:
- `id`
- `key`
- `display_name`
- `status`
- `supports_citations`
- `supports_locale`
- `supports_repeat_runs`

Constraints:
- unique: `key`

### `engine_configs`
Purpose: workspace/project-scoped engine execution config.

Important columns:
- `id`
- `workspace_id`
- `project_id`
- `engine_id`
- `credential_ref`
- `rate_limit_profile`
- `execution_policy_json`
- `status`

Constraints:
- unique active config per `(workspace_id, project_id, engine_id)` or equivalent scoped rule

Indexes:
- `(workspace_id, engine_id)`
- `(project_id, engine_id)`

### `audit_profiles`
Purpose: reusable audit settings.

Important columns:
- `id`
- `project_id`
- `name`
- `status`
- `crawl_depth`
- `max_pages`
- `render_policy`
- `repeat_run_policy`
- `enabled_engine_set_json`
- `config_json`

Constraints:
- unique: `(project_id, name)`

Indexes:
- `(project_id, status)`

### `prompt_libraries`
Purpose: reusable prompt collections.

Important columns:
- `id`
- `project_id`
- `name`
- `status`
- `description`

Constraints:
- unique: `(project_id, name)`

### `prompt_clusters`
Purpose: logical intent grouping.

Important columns:
- `id`
- `prompt_library_id`
- `name`
- `cluster_type`
- `business_importance`
- `locale_scope_json`
- `status`

Constraints:
- unique: `(prompt_library_id, name)`

Indexes:
- `(prompt_library_id, cluster_type)`

### `prompts`
Purpose: atomic prompts.

Important columns:
- `id`
- `prompt_library_id`
- `prompt_cluster_id`
- `text`
- `normalized_text_hash`
- `intent_type`
- `importance_weight`
- `locale_id`
- `status`

Constraints:
- unique: `(prompt_library_id, normalized_text_hash, locale_id)`

Indexes:
- `(prompt_cluster_id)`
- `(prompt_library_id, status)`

### `project_prompt_bindings`
Purpose: apply prompt libraries to projects.

Important columns:
- `id`
- `project_id`
- `prompt_library_id`
- `binding_scope`
- `status`

Constraints:
- unique: `(project_id, prompt_library_id)`

### `schedules`
Purpose: recurring audits.

Important columns:
- `id`
- `project_id`
- `audit_profile_id`
- `cron_expr` or equivalent schedule payload
- `status`
- `next_run_at`
- `last_run_at`

Indexes:
- `(status, next_run_at)`
- `(project_id)`

## 3. Audit orchestration tables
These are mostly immutable per run except checkpoint and job status records.

### `audit_runs`
Purpose: root audit execution record.

Important columns:
- `id`
- `project_id`
- `audit_profile_id`
- `status`
- `started_at`
- `completed_at`
- `trigger_type`
- `triggered_by_user_id`
- `scoring_model_version_id`
- `recommendation_rule_version_id`
- `validation_policy_version_id`
- `frozen_config_json`

Indexes:
- `(project_id, created_at desc)`
- `(status, created_at)`
- `(project_id, status)`

Partition candidate:
- yes, by time once volume grows

### `audit_run_engines`
Purpose: frozen enabled engines for a run.

Important columns:
- `id`
- `audit_run_id`
- `engine_id`
- `engine_config_id`
- `status`

Constraints:
- unique: `(audit_run_id, engine_id)`

### `audit_run_locales`
Purpose: frozen locale set.

Important columns:
- `id`
- `audit_run_id`
- `locale_id`

Constraints:
- unique: `(audit_run_id, locale_id)`

### `audit_run_status_events`
Purpose: append-only status history.

Important columns:
- `id`
- `audit_run_id`
- `from_status`
- `to_status`
- `reason_code`
- `message`

Indexes:
- `(audit_run_id, created_at)`

### `audit_stage_checkpoints`
Purpose: durable stage progress tracking.

Important columns:
- `id`
- `audit_run_id`
- `stage`
- `status`
- `started_at`
- `completed_at`
- `expected_job_count`
- `completed_job_count`
- `failed_job_count`
- `warning_count`
- `checkpoint_payload_json`

Constraints:
- unique: `(audit_run_id, stage)`

Indexes:
- `(audit_run_id, stage)`

### `job_executions`
Purpose: job-level observability and retry history.

Important columns:
- `id`
- `audit_run_id`
- `queue_name`
- `job_type`
- `target_entity_type`
- `target_entity_id`
- `idempotency_key`
- `attempt_number`
- `status`
- `started_at`
- `finished_at`
- `worker_id`
- `error_code`
- `error_message`
- `diagnostics_json`

Constraints:
- unique by idempotency strategy, for example `(queue_name, idempotency_key, attempt_number)`

Indexes:
- `(audit_run_id, queue_name, status)`
- `(status, started_at)`
- `(target_entity_type, target_entity_id)`

Partition candidate:
- yes

### `run_warnings`
Purpose: non-fatal run issues.

Important columns:
- `id`
- `audit_run_id`
- `stage`
- `severity`
- `code`
- `message`
- `entity_type`
- `entity_id`

Indexes:
- `(audit_run_id, stage)`
- `(audit_run_id, severity)`

## 4. Discovery and crawl tables
Immutable per run.

### `crawl_runs`
Purpose: summary for discovery/crawl on a tracked domain.

Important columns:
- `id`
- `audit_run_id`
- `tracked_domain_id`
- `status`
- `started_at`
- `completed_at`
- `pages_discovered`
- `pages_fetched`
- `pages_rendered`

Constraints:
- unique: `(audit_run_id, tracked_domain_id)`

### `robots_snapshots`
Purpose: raw robots evidence.

Important columns:
- `id`
- `audit_run_id`
- `tracked_domain_id`
- `robots_url`
- `http_status`
- `fetched_at`
- `artifact_uri`
- `checksum`
- `parsed_successfully`
- `parser_version`

Constraints:
- unique: `(audit_run_id, tracked_domain_id, robots_url)`

Indexes:
- `(tracked_domain_id, fetched_at desc)`

### `sitemap_snapshots`
Purpose: sitemap evidence.

Important columns:
- `id`
- `audit_run_id`
- `tracked_domain_id`
- `sitemap_url`
- `sitemap_type`
- `http_status`
- `fetched_at`
- `artifact_uri`
- `checksum`
- `parsed_successfully`

Constraints:
- unique: `(audit_run_id, sitemap_url)`

### `sitemap_urls`
Purpose: URLs extracted from a sitemap snapshot.

Important columns:
- `id`
- `sitemap_snapshot_id`
- `url`
- `lastmod`
- `priority`
- `changefreq`
- `normalized_url_hash`

Constraints:
- unique: `(sitemap_snapshot_id, normalized_url_hash)`

Indexes:
- `(sitemap_snapshot_id)`
- `(normalized_url_hash)`

### `page_inventory`
Purpose: canonical page candidates within an audit.

Important columns:
- `id`
- `audit_run_id`
- `tracked_domain_id`
- `url`
- `normalized_url_hash`
- `discovery_source`
- `is_priority`
- `inventory_status`

Constraints:
- unique: `(audit_run_id, normalized_url_hash)`

Indexes:
- `(audit_run_id, is_priority)`
- `(audit_run_id, inventory_status)`

### `crawl_targets`
Purpose: queued crawl targets.

Important columns:
- `id`
- `audit_run_id`
- `page_inventory_id`
- `target_url`
- `fetch_priority`
- `requires_render`
- `crawl_status`

Constraints:
- unique: `(audit_run_id, page_inventory_id)`

Indexes:
- `(audit_run_id, crawl_status, fetch_priority)`

### `page_crawl_decisions`
Purpose: why a page was or was not crawled.

Important columns:
- `id`
- `audit_run_id`
- `page_inventory_id`
- `decision_type`
- `reason_code`
- `reason_detail`

Constraints:
- optional unique: `(audit_run_id, page_inventory_id, decision_type)`

### `page_fetches`
Purpose: raw HTTP fetch attempts.

Important columns:
- `id`
- `audit_run_id`
- `page_inventory_id`
- `attempt_number`
- `requested_url`
- `final_url`
- `http_status`
- `content_type`
- `response_time_ms`
- `headers_json`
- `artifact_uri`
- `checksum`
- `fetch_status`
- `fetched_at`

Constraints:
- unique: `(audit_run_id, page_inventory_id, attempt_number)`

Indexes:
- `(audit_run_id, fetched_at)`
- `(page_inventory_id, attempt_number desc)`
- `(http_status)`

Partition candidate:
- strong yes

### `render_fetches`
Purpose: browser-rendered fetch attempts.

Important columns:
- `id`
- `audit_run_id`
- `page_inventory_id`
- `attempt_number`
- `render_engine`
- `final_url`
- `http_status`
- `render_time_ms`
- `dom_artifact_uri`
- `screenshot_artifact_uri`
- `checksum`
- `render_status`
- `fetched_at`

Constraints:
- unique: `(audit_run_id, page_inventory_id, attempt_number)`

Indexes:
- `(audit_run_id, fetched_at)`
- `(page_inventory_id)`

Partition candidate:
- yes

### `redirect_chains`
Purpose: normalized redirect hops.

Important columns:
- `id`
- `page_fetch_id`
- `hop_number`
- `from_url`
- `to_url`
- `http_status`

Constraints:
- unique: `(page_fetch_id, hop_number)`

### `canonical_mappings`
Purpose: canonical analysis per page/run.

Important columns:
- `id`
- `audit_run_id`
- `page_inventory_id`
- `declared_canonical_url`
- `resolved_canonical_url`
- `canonical_type`
- `is_self_canonical`
- `mismatch_reason`

Constraints:
- unique: `(audit_run_id, page_inventory_id)`

## 5. Page intelligence tables
Immutable per run.

### `page_snapshots`
Purpose: chosen page snapshot for analysis.

Important columns:
- `id`
- `audit_run_id`
- `page_inventory_id`
- `source_type`
- `page_fetch_id`
- `render_fetch_id`
- `final_url`
- `title`
- `meta_description`
- `lang`
- `body_text_artifact_uri`
- `content_hash`
- `snapshot_version`
- `captured_at`

Constraints:
- unique: `(audit_run_id, page_inventory_id, source_type)`

Indexes:
- `(audit_run_id, captured_at)`
- `(page_inventory_id)`

### `page_artifacts`
Purpose: generic page artifact catalog.

Important columns:
- `id`
- `audit_run_id`
- `page_inventory_id`
- `artifact_type`
- `artifact_uri`
- `checksum`
- `mime_type`
- `size_bytes`
- `producer`

Constraints:
- unique: `(audit_run_id, page_inventory_id, artifact_type, checksum)`

### `page_features`
Purpose: normalized structural facts.

Important columns:
- `id`
- `audit_run_id`
- `page_snapshot_id`
- `word_count`
- `paragraph_count`
- `heading_count`
- `list_count`
- `table_count`
- `faq_block_count`
- `image_count`
- `internal_link_count`
- `external_link_count`
- `title_length`
- `meta_description_length`
- `has_author`
- `has_published_date`
- `has_updated_date`
- `feature_extractor_version`

Constraints:
- unique: `(audit_run_id, page_snapshot_id)`

Indexes:
- `(audit_run_id)`
- `(page_snapshot_id)`

### `eligibility_checks`
Purpose: crawl/index/snippet facts.

Important columns:
- `id`
- `audit_run_id`
- `page_snapshot_id`
- `engine_id`
- `check_name`
- `check_value_bool`
- `check_value_text`
- `severity`
- `evidence_json`
- `checker_version`

Constraints:
- unique: `(audit_run_id, page_snapshot_id, engine_id, check_name)`

Indexes:
- `(audit_run_id, engine_id, check_name)`
- `(page_snapshot_id)`

### `extractability_features`
Purpose: answerability and passage usability.

Important columns:
- `id`
- `audit_run_id`
- `page_snapshot_id`
- `answer_first_score`
- `passage_clarity_score`
- `entity_clarity_score`
- `evidence_density_score`
- `structure_score`
- `trust_signal_score`
- `extractor_version`

Constraints:
- unique: `(audit_run_id, page_snapshot_id)`

### `freshness_features`
Purpose: freshness evidence.

Important columns:
- `id`
- `audit_run_id`
- `page_snapshot_id`
- `visible_updated_at`
- `sitemap_lastmod`
- `content_age_days`
- `freshness_bucket`
- `freshness_score`
- `extractor_version`

Constraints:
- unique: `(audit_run_id, page_snapshot_id)`

Indexes:
- `(audit_run_id, freshness_bucket)`

### `schema_entities`
Purpose: parsed structured data.

Important columns:
- `id`
- `audit_run_id`
- `page_snapshot_id`
- `schema_type`
- `entity_name`
- `entity_identifier`
- `raw_entity_json`
- `schema_parser_version`

Indexes:
- `(page_snapshot_id, schema_type)`

### `accessibility_features`
Purpose: accessibility and agent-compatibility.

Important columns:
- `id`
- `audit_run_id`
- `page_snapshot_id`
- `has_landmarks`
- `aria_label_count`
- `button_without_label_count`
- `form_control_without_label_count`
- `heading_nesting_score`
- `accessibility_score`
- `extractor_version`

Constraints:
- unique: `(audit_run_id, page_snapshot_id)`

### `authority_features`
Purpose: optional authority enrichments.

Important columns:
- `id`
- `audit_run_id`
- `tracked_domain_id`
- `page_snapshot_id`
- `provider`
- `metric_name`
- `metric_value_numeric`
- `metric_value_text`
- `provider_snapshot_at`

Constraints:
- unique composite across audit, target, provider, and metric name if used

## 6. Prompt observation tables
Immutable per run and likely high-volume.

### `prompt_runs`
Purpose: one logical prompt execution unit.

Important columns:
- `id`
- `audit_run_id`
- `prompt_id`
- `engine_id`
- `locale_id`
- `execution_policy_json`
- `planned_attempt_count`
- `status`
- `started_at`
- `completed_at`

Constraints:
- unique: `(audit_run_id, prompt_id, engine_id, locale_id)`

Indexes:
- `(audit_run_id, engine_id, status)`
- `(prompt_id, engine_id, locale_id)`

Partition candidate:
- strong yes

### `prompt_run_attempts`
Purpose: retries and repeated attempts.

Important columns:
- `id`
- `prompt_run_id`
- `attempt_number`
- `adapter_version`
- `status`
- `raw_artifact_uri`
- `response_time_ms`
- `executed_at`
- `parser_confidence`
- `diagnostics_json`

Constraints:
- unique: `(prompt_run_id, attempt_number)`

Indexes:
- `(prompt_run_id, attempt_number)`
- `(status, executed_at)`

Partition candidate:
- yes

### `prompt_run_artifacts`
Purpose: prompt artifact catalog.

Important columns:
- `id`
- `prompt_run_id`
- `prompt_run_attempt_id`
- `artifact_type`
- `artifact_uri`
- `checksum`
- `mime_type`
- `size_bytes`

Constraints:
- unique: `(prompt_run_id, prompt_run_attempt_id, artifact_type, checksum)`

### `mentions`
Purpose: normalized target/competitor mentions.

Important columns:
- `id`
- `prompt_run_attempt_id`
- `mentioned_domain`
- `mention_type`
- `mention_text`
- `position_start`
- `position_end`
- `confidence`

Indexes:
- `(prompt_run_attempt_id, mention_type)`
- `(mentioned_domain)`

### `citations`
Purpose: normalized citations.

Important columns:
- `id`
- `prompt_run_attempt_id`
- `citation_order`
- `cited_domain`
- `cited_url`
- `normalized_url_hash`
- `citation_type`
- `is_target_domain`
- `is_competitor_domain`
- `confidence`

Constraints:
- unique: `(prompt_run_attempt_id, citation_order, normalized_url_hash)`

Indexes:
- `(prompt_run_attempt_id, citation_order)`
- `(cited_domain)`
- `(is_target_domain, is_competitor_domain)`

Partition candidate:
- strong yes

### `citation_domains`
Purpose: rolled-up domain view for a prompt attempt.

Important columns:
- `id`
- `prompt_run_attempt_id`
- `cited_domain`
- `citation_count`
- `best_position`
- `is_target_domain`
- `is_competitor_domain`

Constraints:
- unique: `(prompt_run_attempt_id, cited_domain)`

### `prompt_visibility_features`
Purpose: prompt-level visibility facts.

Important columns:
- `id`
- `audit_run_id`
- `prompt_run_id`
- `mention_rate`
- `citation_rate`
- `best_citation_position`
- `top_cited_page_url`
- `target_present_bool`
- `target_cited_bool`
- `competitor_win_bool`
- `normalizer_version`

Constraints:
- unique: `(audit_run_id, prompt_run_id)`

Indexes:
- `(audit_run_id, target_cited_bool)`
- `(audit_run_id, competitor_win_bool)`

### `competitor_prompt_outcomes`
Purpose: prompt competition summary.

Important columns:
- `id`
- `audit_run_id`
- `prompt_run_id`
- `competitor_domain_id`
- `won_visibility_bool`
- `won_citation_bool`
- `best_citation_position`
- `cited_url`
- `evidence_attempt_id`

Constraints:
- unique: `(audit_run_id, prompt_run_id, competitor_domain_id)`

## 7. Scoring tables
Immutable, versioned, derived.

### `scoring_model_versions`
Purpose: scoring formula registry.

Important columns:
- `id`
- `version_key`
- `status`
- `description`
- `weights_json`
- `released_at`

Constraints:
- unique: `version_key`

### `page_scores`
Purpose: page-level score output.

Important columns:
- `id`
- `audit_run_id`
- `page_snapshot_id`
- `engine_id`
- `scoring_model_version_id`
- `eligibility_score`
- `extractability_score`
- `authority_score`
- `momentum_score`
- `overall_page_score`
- `score_inputs_json`

Constraints:
- unique: `(audit_run_id, page_snapshot_id, engine_id, scoring_model_version_id)`

Indexes:
- `(audit_run_id, engine_id)`
- `(page_snapshot_id)`

### `domain_scores`
Purpose: domain-level score output.

Important columns:
- `id`
- `audit_run_id`
- `tracked_domain_id`
- `engine_id`
- `scoring_model_version_id`
- component scores
- `overall_domain_score`
- `score_inputs_json`

Constraints:
- unique: `(audit_run_id, tracked_domain_id, engine_id, scoring_model_version_id)`

### `engine_scores`
Purpose: run x engine scorecard.

Important columns:
- `id`
- `audit_run_id`
- `engine_id`
- `scoring_model_version_id`
- `eligibility_score`
- `extractability_score`
- `visibility_score`
- `authority_score`
- `momentum_score`
- `overall_engine_score`
- `coverage_count`
- `score_inputs_json`

Constraints:
- unique: `(audit_run_id, engine_id, scoring_model_version_id)`

Indexes:
- `(audit_run_id, engine_id)`

### `prompt_cluster_scores`
Purpose: prompt cluster aggregate scores.

Important columns:
- `id`
- `audit_run_id`
- `prompt_cluster_id`
- `engine_id`
- `scoring_model_version_id`
- `visibility_score`
- `target_prompt_win_rate`
- `citation_rate`
- `competitor_win_rate`
- `overall_cluster_score`

Constraints:
- unique: `(audit_run_id, prompt_cluster_id, engine_id, scoring_model_version_id)`

Indexes:
- `(audit_run_id, engine_id)`
- `(prompt_cluster_id)`

## 8. Optimization tables
Mostly immutable per audit, except recommendation workflow state.

### `recommendation_rule_versions`
Purpose: ruleset registry.

Important columns:
- `id`
- `version_key`
- `status`
- `description`
- `ruleset_artifact_uri`
- `released_at`

Constraints:
- unique: `version_key`

### `issues`
Purpose: normalized detected problems.

Important columns:
- `id`
- `audit_run_id`
- `issue_type`
- `severity`
- `confidence`
- `title`
- `summary`
- `evidence_json`
- `detector_version`

Indexes:
- `(audit_run_id, severity, issue_type)`
- `(audit_run_id, confidence desc)`

### `issue_targets`
Purpose: polymorphic issue linkage.

Important columns:
- `id`
- `issue_id`
- `target_type`
- `target_id`
- `impact_scope`

Constraints:
- unique: `(issue_id, target_type, target_id)`

Indexes:
- `(target_type, target_id)`

### `opportunities`
Purpose: ranked improvement opportunities.

Important columns:
- `id`
- `audit_run_id`
- `source_issue_id`
- `opportunity_type`
- `target_type`
- `target_id`
- `prompt_cluster_id`
- `engine_id`
- `business_importance`
- `opportunity_score`
- `summary`

Indexes:
- `(audit_run_id, opportunity_score desc)`
- `(target_type, target_id)`

### `recommendations`
Purpose: operational improvement work items.

Important columns:
- `id`
- `audit_run_id`
- `recommendation_rule_version_id`
- `opportunity_id`
- `recommendation_type`
- `title`
- `summary`
- `why_it_matters`
- `expected_impact`
- `confidence`
- `effort_band`
- `priority_score`
- `status`
- `state_changed_at`
- `state_changed_by_user_id`
- `evidence_json`
- `validation_plan_id`

Indexes:
- `(audit_run_id, status, priority_score desc)`
- `(audit_run_id, recommendation_type)`
- `(state_changed_by_user_id)`

Mutability:
- recommendation content is immutable per audit
- recommendation workflow state is mutable

### `recommendation_targets`
Purpose: affected entities for a recommendation.

Important columns:
- `id`
- `recommendation_id`
- `target_type`
- `target_id`
- `role`

Constraints:
- unique: `(recommendation_id, target_type, target_id, role)`

### `impact_estimates`
Purpose: factorized priority rationale.

Important columns:
- `id`
- `recommendation_id`
- `expected_impact`
- `confidence`
- `business_importance`
- `effort_band`
- `priority_score`
- `factor_breakdown_json`
- `impact_model_version`

Constraints:
- unique: `(recommendation_id)`

### `validation_plans`
Purpose: recommendation success measurement.

Important columns:
- `id`
- `audit_run_id`
- `recommendation_id`
- `validation_metric`
- `baseline_value_numeric`
- `baseline_value_text`
- `success_threshold`
- `check_window_days`
- `validation_scope_json`
- `notes`

Constraints:
- unique: `(recommendation_id)`

## 9. Reporting and analytics tables
Immutable snapshots and export records.

### `trend_snapshots`
Purpose: stable score history.

Important columns:
- `id`
- `project_id`
- `audit_run_id`
- `snapshot_grain`
- `grain_id`
- `scoring_model_version_id`
- `recommendation_rule_version_id`
- `overall_score`
- `delta_from_previous`
- `gained_prompts`
- `lost_prompts`
- `gained_citations`
- `lost_citations`
- `snapshot_payload_json`

Constraints:
- unique: `(audit_run_id, snapshot_grain, grain_id, scoring_model_version_id)`

Indexes:
- `(project_id, snapshot_grain, created_at desc)`
- `(grain_id, snapshot_grain)`

Partition candidate:
- yes

### `benchmark_snapshots`
Purpose: target-vs-competitor comparisons.

Important columns:
- `id`
- `audit_run_id`
- `engine_id`
- `prompt_cluster_id`
- `target_domain_id`
- `competitor_domain_id`
- `comparison_payload_json`

Constraints:
- unique composite across run, comparison scope, and competitor

### `report_exports`
Purpose: export job records.

Important columns:
- `id`
- `audit_run_id`
- `requested_by_user_id`
- `export_type`
- `status`
- `scope_json`
- `artifact_uri`
- `completed_at`
- `error_code`

Indexes:
- `(audit_run_id, created_at desc)`
- `(status, created_at)`

### `materialized_views_registry`
Purpose: read-model refresh bookkeeping.

Important columns:
- `id`
- `view_name`
- `last_refreshed_at`
- `source_audit_run_id`
- `refresh_status`
- `refresh_diagnostics_json`

Constraints:
- unique: `view_name`

## 10. Partitioning guidance
Strong partition candidates:
- `audit_runs`
- `job_executions`
- `page_fetches`
- `render_fetches`
- `page_snapshots`
- `prompt_runs`
- `prompt_run_attempts`
- `citations`
- `trend_snapshots`

Default partition strategy:
- monthly by `created_at` for event-heavy tables
- optionally subpartition or hash by `project_id` later

## 11. Indexing guidance
Optimize for:
- latest audits by project
- all entities for one audit run
- prompt results by engine and cluster
- page findings by audit and severity
- recommendation board by status and priority
- trend lines by project/grain/time

High-value indexes:
- `audit_runs(project_id, created_at desc)`
- `page_inventory(audit_run_id, normalized_url_hash)`
- `page_fetches(page_inventory_id, attempt_number desc)`
- `prompt_runs(audit_run_id, engine_id, status)`
- `citations(prompt_run_attempt_id, citation_order)`
- `issues(audit_run_id, severity, issue_type)`
- `recommendations(audit_run_id, status, priority_score desc)`
- `trend_snapshots(project_id, snapshot_grain, created_at desc)`

## 12. Referential integrity and deletion policy
- do not hard-delete parent config rows that are referenced by immutable audit data
- prefer `inactive` status or soft delete for config tables
- preserve audit-time evidence even if config is later removed
- for mutable external references, keep both FK and frozen denormalized snapshot fields where needed

## 13. Implementation order
1. Project Control tables
2. Audit orchestration tables
3. Discovery and crawl tables
4. Page intelligence tables
5. Prompt observation tables
6. Scoring tables
7. Optimization tables
8. Trend and export tables
