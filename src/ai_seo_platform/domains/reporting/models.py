from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ai_seo_platform.db.base import Base
from ai_seo_platform.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class AuditReportArtifact(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_report_artifacts"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "report_type", "format", name="uq_audit_report_artifacts_run_type_format"),
        Index("ix_audit_report_artifacts_run_generated", "audit_run_id", "generated_at"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    report_type: Mapped[str] = mapped_column(String(64), nullable=False)
    format: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="generated")
    artifact_uri: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    report_payload_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ProjectTrendSnapshot(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "project_trend_snapshots"
    __table_args__ = (
        UniqueConstraint("project_id", "audit_run_id", name="uq_project_trend_snapshots_project_audit"),
        Index("ix_project_trend_snapshots_project_created", "project_id", "created_at"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    overall_score: Mapped[str | None] = mapped_column(String(32), nullable=True)
    visibility_score: Mapped[str | None] = mapped_column(String(32), nullable=True)
    issue_count: Mapped[int] = mapped_column(nullable=False, default=0)
    recommendation_count: Mapped[int] = mapped_column(nullable=False, default=0)
    page_count: Mapped[int] = mapped_column(nullable=False, default=0)
    snapshot_payload_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
