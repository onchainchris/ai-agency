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
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from ai_seo_platform.db.base import Base
from ai_seo_platform.db.mixins import AuditFieldsMixin, TimestampMixin, UUIDPrimaryKeyMixin


class Locale(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "locales"

    code: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    country_code: Mapped[str] = mapped_column(String(8), nullable=False)
    language_code: Mapped[str] = mapped_column(String(8), nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")


class Workspace(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "workspaces"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    default_locale_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("locales.id"), nullable=True
    )


class User(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class WorkspaceMembership(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "workspace_memberships"
    __table_args__ = (
        UniqueConstraint("workspace_id", "user_id", name="uq_workspace_memberships_workspace_user"),
        Index("ix_workspace_memberships_workspace_role", "workspace_id", "role"),
        Index("ix_workspace_memberships_user_id", "user_id"),
    )

    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    role: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Project(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "projects"
    __table_args__ = (
        UniqueConstraint("workspace_id", "slug", name="uq_projects_workspace_slug"),
        Index("ix_projects_workspace_status", "workspace_id", "status"),
    )

    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    primary_domain_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tracked_domains.id"), nullable=True
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class TrackedDomain(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "tracked_domains"
    __table_args__ = (
        UniqueConstraint("project_id", "normalized_domain", name="uq_tracked_domains_project_domain"),
        Index("ix_tracked_domains_project_id", "project_id"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    host: Mapped[str] = mapped_column(String(255), nullable=False)
    scheme: Mapped[str] = mapped_column(String(16), nullable=False, default="https")
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    normalized_domain: Mapped[str] = mapped_column(String(255), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class CompetitorDomain(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "competitor_domains"
    __table_args__ = (
        UniqueConstraint(
            "project_id", "normalized_domain", name="uq_competitor_domains_project_domain"
        ),
        Index("ix_competitor_domains_project_priority", "project_id", "priority"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    normalized_domain: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class Engine(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "engines"

    key: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    supports_citations: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    supports_locale: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    supports_repeat_runs: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )


class EngineConfig(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "engine_configs"
    __table_args__ = (
        UniqueConstraint(
            "workspace_id", "project_id", "engine_id", name="uq_engine_configs_scope_engine"
        ),
        Index("ix_engine_configs_workspace_engine", "workspace_id", "engine_id"),
        Index("ix_engine_configs_project_engine", "project_id", "engine_id"),
    )

    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id"), nullable=False)
    project_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("projects.id"), nullable=True)
    engine_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("engines.id"), nullable=False)
    credential_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    rate_limit_profile: Mapped[str | None] = mapped_column(String(128), nullable=True)
    execution_policy_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")


class AuditProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "audit_profiles"
    __table_args__ = (
        UniqueConstraint("project_id", "name", name="uq_audit_profiles_project_name"),
        Index("ix_audit_profiles_project_status", "project_id", "status"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    crawl_depth: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    max_pages: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    render_policy: Mapped[str] = mapped_column(String(64), nullable=False, default="selective")
    repeat_run_policy: Mapped[str | None] = mapped_column(String(64), nullable=True)
    enabled_engine_set_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    config_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class PromptLibrary(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "prompt_libraries"
    __table_args__ = (
        UniqueConstraint("project_id", "name", name="uq_prompt_libraries_project_name"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class PromptCluster(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "prompt_clusters"
    __table_args__ = (
        UniqueConstraint("prompt_library_id", "name", name="uq_prompt_clusters_library_name"),
        Index("ix_prompt_clusters_library_type", "prompt_library_id", "cluster_type"),
    )

    prompt_library_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("prompt_libraries.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    cluster_type: Mapped[str] = mapped_column(String(64), nullable=False)
    business_importance: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=1.0)
    locale_scope_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")


class Prompt(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "prompts"
    __table_args__ = (
        UniqueConstraint(
            "prompt_library_id", "normalized_text_hash", "locale_id", name="uq_prompts_library_hash_locale"
        ),
        Index("ix_prompts_cluster_id", "prompt_cluster_id"),
        Index("ix_prompts_library_status", "prompt_library_id", "status"),
    )

    prompt_library_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("prompt_libraries.id"), nullable=False
    )
    prompt_cluster_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("prompt_clusters.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_text_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    intent_type: Mapped[str] = mapped_column(String(64), nullable=False)
    importance_weight: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=1.0)
    locale_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("locales.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")


class ProjectPromptBinding(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "project_prompt_bindings"
    __table_args__ = (
        UniqueConstraint(
            "project_id", "prompt_library_id", name="uq_project_prompt_bindings_project_library"
        ),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    prompt_library_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("prompt_libraries.id"), nullable=False
    )
    binding_scope: Mapped[str] = mapped_column(String(64), nullable=False, default="full-library")
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")


class Schedule(Base, UUIDPrimaryKeyMixin, TimestampMixin, AuditFieldsMixin):
    __tablename__ = "schedules"
    __table_args__ = (
        Index("ix_schedules_status_next_run_at", "status", "next_run_at"),
        Index("ix_schedules_project_id", "project_id"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    audit_profile_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_profiles.id"), nullable=False)
    cron_expr: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="active")
    next_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
