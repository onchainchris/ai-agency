from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from ai_seo_platform.db.base import Base
from ai_seo_platform.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class PageFeatureSet(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "page_feature_sets"
    __table_args__ = (
        UniqueConstraint("page_snapshot_id", name="uq_page_feature_sets_snapshot"),
        Index("ix_page_feature_sets_run_snapshot", "audit_run_id", "page_snapshot_id"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    page_snapshot_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("page_snapshots.id"), nullable=False)
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    status_code_ok: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_html: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    title_present: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    meta_description_present: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    canonical_present: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    h1_present: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    heading_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    word_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    internal_link_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    freshness_signal: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    feature_payload_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class PageIssue(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "page_issues"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "page_snapshot_id", "code", name="uq_page_issues_run_snapshot_code"),
        Index("ix_page_issues_run_severity", "audit_run_id", "severity"),
        Index("ix_page_issues_run_code", "audit_run_id", "code"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    page_snapshot_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("page_snapshots.id"), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    code: Mapped[str] = mapped_column(String(128), nullable=False)
    severity: Mapped[str] = mapped_column(String(32), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    recommendation_hint: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="open")


class PageScore(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "page_scores"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "page_snapshot_id", name="uq_page_scores_run_snapshot"),
        Index("ix_page_scores_run_overall", "audit_run_id", "overall_score"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    page_snapshot_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("page_snapshots.id"), nullable=False)
    scoring_model_version_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("scoring_model_versions.id"), nullable=True
    )
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    eligibility_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    extractability_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    overall_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    diagnostics_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DomainScore(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "domain_scores"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "tracked_domain_id", name="uq_domain_scores_run_domain"),
        Index("ix_domain_scores_run_overall", "audit_run_id", "overall_score"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    tracked_domain_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tracked_domains.id"), nullable=True
    )
    scoring_model_version_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("scoring_model_versions.id"), nullable=True
    )
    normalized_domain: Mapped[str] = mapped_column(String(255), nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    average_eligibility_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    average_extractability_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    overall_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    diagnostics_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class AuditScorecard(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_scorecards"
    __table_args__ = (
        UniqueConstraint("audit_run_id", name="uq_audit_scorecards_run"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    scoring_model_version_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("scoring_model_versions.id"), nullable=True
    )
    page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    issue_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    average_eligibility_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    average_extractability_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    overall_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    score_payload_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class Recommendation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "recommendations"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "code", name="uq_recommendations_run_code"),
        Index("ix_recommendations_run_priority", "audit_run_id", "priority"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    recommendation_rule_version_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("recommendation_rule_versions.id"), nullable=True
    )
    code: Mapped[str] = mapped_column(String(128), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_scope: Mapped[str] = mapped_column(String(64), nullable=False, default="page")
    affected_page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    effort: Mapped[str] = mapped_column(String(32), nullable=False, default="medium")
    confidence_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0.5)
    recommendation_payload_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="open")
    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ValidationPlan(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "validation_plans"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "recommendation_id", name="uq_validation_plans_run_recommendation"),
        Index("ix_validation_plans_run_status", "audit_run_id", "status"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    recommendation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("recommendations.id"), nullable=False)
    metric_name: Mapped[str] = mapped_column(String(128), nullable=False)
    baseline_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    target_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    check_after_days: Mapped[int] = mapped_column(Integer, nullable=False, default=14)
    measure_scope: Mapped[str] = mapped_column(String(64), nullable=False, default="audit")
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="planned")
    validation_payload_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
