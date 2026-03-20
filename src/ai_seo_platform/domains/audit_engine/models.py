from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from ai_seo_platform.db.base import Base
from ai_seo_platform.db.mixins import AuditFieldsMixin, TimestampMixin, UUIDPrimaryKeyMixin


class ScoringModelVersion(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "scoring_model_versions"

    version_key: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    weights_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class RecommendationRuleVersion(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "recommendation_rule_versions"

    version_key: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    ruleset_artifact_uri: Mapped[str | None] = mapped_column(String(512), nullable=True)
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ValidationPolicyVersion(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "validation_policy_versions"

    version_key: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    policy_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AuditRun(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "audit_runs"
    __table_args__ = (
        Index("ix_audit_runs_project_created_at", "project_id", "created_at"),
        Index("ix_audit_runs_status_created_at", "status", "created_at"),
        Index("ix_audit_runs_project_status", "project_id", "status"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    audit_profile_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_profiles.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="created")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    trigger_type: Mapped[str] = mapped_column(String(64), nullable=False, default="manual")
    triggered_by_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    scoring_model_version_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("scoring_model_versions.id"), nullable=True
    )
    recommendation_rule_version_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("recommendation_rule_versions.id"), nullable=True
    )
    validation_policy_version_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("validation_policy_versions.id"), nullable=True
    )
    frozen_config_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class AuditRunEngine(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_run_engines"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "engine_id", name="uq_audit_run_engines_run_engine"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    engine_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("engines.id"), nullable=False)
    engine_config_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("engine_configs.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="queued")


class AuditRunLocale(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_run_locales"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "locale_id", name="uq_audit_run_locales_run_locale"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    locale_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("locales.id"), nullable=False)


class AuditRunStatusEvent(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "audit_run_status_events"
    __table_args__ = (Index("ix_audit_run_status_events_run_created_at", "audit_run_id", "created_at"),)

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(64), nullable=True)
    to_status: Mapped[str] = mapped_column(String(64), nullable=False)
    reason_code: Mapped[str | None] = mapped_column(String(128), nullable=True)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class AuditStageCheckpoint(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_stage_checkpoints"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "stage", name="uq_audit_stage_checkpoints_run_stage"),
        Index("ix_audit_stage_checkpoints_run_stage", "audit_run_id", "stage"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    stage: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="pending")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expected_job_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completed_job_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed_job_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    warning_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    checkpoint_payload_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class JobExecution(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "job_executions"
    __table_args__ = (
        UniqueConstraint("queue_name", "idempotency_key", "attempt_number", name="uq_job_executions_idempotency_attempt"),
        Index("ix_job_executions_run_queue_status", "audit_run_id", "queue_name", "status"),
        Index("ix_job_executions_status_started_at", "status", "started_at"),
        Index("ix_job_executions_target", "target_entity_type", "target_entity_id"),
    )

    audit_run_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("audit_runs.id"), nullable=True)
    queue_name: Mapped[str] = mapped_column(String(128), nullable=False)
    job_type: Mapped[str] = mapped_column(String(128), nullable=False)
    target_entity_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    target_entity_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    idempotency_key: Mapped[str] = mapped_column(String(255), nullable=False)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="queued")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    worker_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(128), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    diagnostics_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class RunWarning(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "run_warnings"
    __table_args__ = (
        Index("ix_run_warnings_run_stage", "audit_run_id", "stage"),
        Index("ix_run_warnings_run_severity", "audit_run_id", "severity"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    stage: Mapped[str] = mapped_column(String(128), nullable=False)
    severity: Mapped[str] = mapped_column(String(64), nullable=False)
    code: Mapped[str] = mapped_column(String(128), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    entity_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    entity_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)

