from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class APIEnvelope(BaseModel):
    data: object
    meta: dict[str, object] = Field(default_factory=dict)


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ProjectCreate(BaseModel):
    workspace_id: uuid.UUID
    name: str
    slug: str
    description: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    status: str | None = None
    description: str | None = None
    primary_domain_id: uuid.UUID | None = None


class ProjectRead(ORMModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    name: str
    slug: str
    status: str
    primary_domain_id: uuid.UUID | None
    description: str | None
    created_at: datetime
    updated_at: datetime


class TrackedDomainCreate(BaseModel):
    host: str
    scheme: str = "https"
    is_primary: bool = False
    notes: str | None = None


class TrackedDomainUpdate(BaseModel):
    host: str | None = None
    scheme: str | None = None
    is_primary: bool | None = None
    status: str | None = None
    notes: str | None = None


class TrackedDomainRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    host: str
    scheme: str
    is_primary: bool
    status: str
    normalized_domain: str
    notes: str | None
    created_at: datetime
    updated_at: datetime


class CompetitorDomainCreate(BaseModel):
    normalized_domain: str
    display_name: str
    priority: int = 100
    notes: str | None = None


class CompetitorDomainUpdate(BaseModel):
    display_name: str | None = None
    priority: int | None = None
    status: str | None = None
    notes: str | None = None


class CompetitorDomainRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    normalized_domain: str
    display_name: str
    status: str
    priority: int
    notes: str | None
    created_at: datetime
    updated_at: datetime


class PromptLibraryCreate(BaseModel):
    name: str
    description: str | None = None


class PromptLibraryUpdate(BaseModel):
    name: str | None = None
    status: str | None = None
    description: str | None = None


class PromptLibraryRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    status: str
    description: str | None
    created_at: datetime
    updated_at: datetime


class AuditProfileCreate(BaseModel):
    name: str
    crawl_depth: int = 2
    max_pages: int = 100
    render_policy: str = "selective"
    repeat_run_policy: str | None = None
    enabled_engine_set_json: dict | None = None
    config_json: dict | None = None


class AuditProfileUpdate(BaseModel):
    name: str | None = None
    status: str | None = None
    crawl_depth: int | None = None
    max_pages: int | None = None
    render_policy: str | None = None
    repeat_run_policy: str | None = None
    enabled_engine_set_json: dict | None = None
    config_json: dict | None = None


class AuditProfileRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    status: str
    crawl_depth: int
    max_pages: int
    render_policy: str
    repeat_run_policy: str | None
    enabled_engine_set_json: dict | None
    config_json: dict | None
    created_at: datetime
    updated_at: datetime


class WorkspaceRead(ORMModel):
    id: uuid.UUID
    name: str
    slug: str
    status: str
    default_locale_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime


class LocaleRead(ORMModel):
    id: uuid.UUID
    code: str
    country_code: str
    language_code: str
    timezone: str
    is_active: bool


class EngineRead(ORMModel):
    id: uuid.UUID
    key: str
    display_name: str
    status: str
    supports_citations: bool
    supports_locale: bool
    supports_repeat_runs: bool


class WorkspaceMembershipRead(ORMModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    user_id: uuid.UUID
    role: str
    status: str
    joined_at: datetime
    created_at: datetime
    updated_at: datetime


class EngineConfigCreate(BaseModel):
    workspace_id: uuid.UUID
    engine_id: uuid.UUID
    credential_ref: str | None = None
    rate_limit_profile: str | None = None
    execution_policy_json: dict | None = None


class EngineConfigUpdate(BaseModel):
    credential_ref: str | None = None
    rate_limit_profile: str | None = None
    execution_policy_json: dict | None = None
    status: str | None = None


class EngineConfigRead(ORMModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    project_id: uuid.UUID | None
    engine_id: uuid.UUID
    credential_ref: str | None
    rate_limit_profile: str | None
    execution_policy_json: dict | None
    status: str
    created_at: datetime
    updated_at: datetime


class PromptClusterCreate(BaseModel):
    name: str
    cluster_type: str
    business_importance: Decimal = Decimal("1.0")
    locale_scope_json: dict | None = None


class PromptClusterRead(ORMModel):
    id: uuid.UUID
    prompt_library_id: uuid.UUID
    name: str
    cluster_type: str
    business_importance: Decimal
    locale_scope_json: dict | None
    status: str
    created_at: datetime
    updated_at: datetime


class PromptCreate(BaseModel):
    prompt_cluster_id: uuid.UUID
    text: str
    normalized_text_hash: str
    intent_type: str
    importance_weight: Decimal = Decimal("1.0")
    locale_id: uuid.UUID | None = None


class PromptRead(ORMModel):
    id: uuid.UUID
    prompt_library_id: uuid.UUID
    prompt_cluster_id: uuid.UUID
    text: str
    normalized_text_hash: str
    intent_type: str
    importance_weight: Decimal
    locale_id: uuid.UUID | None
    status: str
    created_at: datetime
    updated_at: datetime


class ScheduleCreate(BaseModel):
    audit_profile_id: uuid.UUID
    cron_expr: str
    next_run_at: datetime | None = None


class ScheduleUpdate(BaseModel):
    cron_expr: str | None = None
    status: str | None = None
    next_run_at: datetime | None = None
    last_run_at: datetime | None = None


class ScheduleRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    audit_profile_id: uuid.UUID
    cron_expr: str
    status: str
    next_run_at: datetime | None
    last_run_at: datetime | None
    created_at: datetime
    updated_at: datetime
