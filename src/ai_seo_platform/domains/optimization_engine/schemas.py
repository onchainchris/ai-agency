from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PageFeatureSetRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    page_snapshot_id: uuid.UUID
    url: str
    status_code_ok: bool
    is_html: bool
    title_present: bool
    meta_description_present: bool
    canonical_present: bool
    h1_present: bool
    heading_count: int
    word_count: int
    internal_link_count: int
    freshness_signal: bool
    feature_payload_json: dict | None
    created_at: datetime
    updated_at: datetime


class PageIssueRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    page_snapshot_id: uuid.UUID
    category: str
    code: str
    severity: str
    message: str
    recommendation_hint: str | None
    evidence_json: dict | None
    status: str
    created_at: datetime
    updated_at: datetime


class PageScoreRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    page_snapshot_id: uuid.UUID
    scoring_model_version_id: uuid.UUID | None
    url: str
    eligibility_score: Decimal
    extractability_score: Decimal
    overall_score: Decimal
    diagnostics_json: dict | None
    created_at: datetime
    updated_at: datetime


class DomainScoreRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    tracked_domain_id: uuid.UUID | None
    scoring_model_version_id: uuid.UUID | None
    normalized_domain: str
    page_count: int
    average_eligibility_score: Decimal
    average_extractability_score: Decimal
    overall_score: Decimal
    diagnostics_json: dict | None
    created_at: datetime
    updated_at: datetime


class AuditScorecardRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    scoring_model_version_id: uuid.UUID | None
    page_count: int
    issue_count: int
    average_eligibility_score: Decimal
    average_extractability_score: Decimal
    overall_score: Decimal
    score_payload_json: dict | None
    created_at: datetime
    updated_at: datetime


class RecommendationRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    recommendation_rule_version_id: uuid.UUID | None
    code: str
    category: str
    priority: int
    title: str
    summary: str
    rationale: str | None
    target_scope: str
    affected_page_count: int
    effort: str
    confidence_score: Decimal
    recommendation_payload_json: dict | None
    status: str
    generated_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ValidationPlanRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    recommendation_id: uuid.UUID
    metric_name: str
    baseline_value: str | None
    target_value: str | None
    check_after_days: int
    measure_scope: str
    instructions: str | None
    status: str
    validation_payload_json: dict | None
    created_at: datetime
    updated_at: datetime
