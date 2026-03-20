from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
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


class PromptRun(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "prompt_runs"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "prompt_id", "engine_id", "locale_id", "run_index", name="uq_prompt_runs_scope_run"),
        Index("ix_prompt_runs_audit_engine", "audit_run_id", "engine_id"),
        Index("ix_prompt_runs_status", "status", "created_at"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    prompt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("prompts.id"), nullable=False)
    engine_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("engines.id"), nullable=False)
    locale_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("locales.id"), nullable=True)
    run_index: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    adapter_key: Mapped[str] = mapped_column(String(128), nullable=False)
    execution_mode: Mapped[str] = mapped_column(String(64), nullable=False, default="heuristic")
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="completed")
    prompt_text: Mapped[str] = mapped_column(Text, nullable=False)
    grounded: Mapped[bool] = mapped_column(nullable=False, default=False)
    mention_target_domain: Mapped[bool] = mapped_column(nullable=False, default=False)
    citation_target_domain: Mapped[bool] = mapped_column(nullable=False, default=False)
    response_artifact_uri: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    response_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    response_summary_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    top_cited_domain: Mapped[str | None] = mapped_column(String(255), nullable=True)
    top_cited_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(128), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)


class PromptCitation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "prompt_citations"
    __table_args__ = (
        UniqueConstraint("prompt_run_id", "position", name="uq_prompt_citations_run_position"),
        Index("ix_prompt_citations_run_target", "prompt_run_id", "is_target_domain"),
    )

    prompt_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("prompt_runs.id"), nullable=False)
    domain: Mapped[str] = mapped_column(String(255), nullable=False)
    url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    title: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False, default="citation")
    is_target_domain: Mapped[bool] = mapped_column(nullable=False, default=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class PromptMention(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "prompt_mentions"
    __table_args__ = (
        Index("ix_prompt_mentions_run_domain", "prompt_run_id", "domain"),
    )

    prompt_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("prompt_runs.id"), nullable=False)
    domain: Mapped[str] = mapped_column(String(255), nullable=False)
    mention_type: Mapped[str] = mapped_column(String(64), nullable=False, default="brand")
    is_target_domain: Mapped[bool] = mapped_column(nullable=False, default=False)
    context_text: Mapped[str | None] = mapped_column(Text, nullable=True)


class PromptVisibilityScore(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "prompt_visibility_scores"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "prompt_id", "engine_id", name="uq_prompt_visibility_scores_scope"),
        Index("ix_prompt_visibility_scores_audit_engine", "audit_run_id", "engine_id"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    prompt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("prompts.id"), nullable=False)
    engine_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("engines.id"), nullable=False)
    locale_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("locales.id"), nullable=True)
    run_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mention_rate: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    citation_rate: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    average_citation_position: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    visibility_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    top_cited_domain: Mapped[str | None] = mapped_column(String(255), nullable=True)
    top_cited_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    diagnostics_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class EngineVisibilityScore(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "engine_visibility_scores"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "engine_id", name="uq_engine_visibility_scores_scope"),
        Index("ix_engine_visibility_scores_audit_score", "audit_run_id", "visibility_score"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    engine_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("engines.id"), nullable=False)
    prompt_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mention_rate: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    citation_rate: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    visibility_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    share_of_voice_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    diagnostics_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
