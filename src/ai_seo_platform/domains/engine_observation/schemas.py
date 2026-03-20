from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PromptRunRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    prompt_id: uuid.UUID
    engine_id: uuid.UUID
    locale_id: uuid.UUID | None
    run_index: int
    adapter_key: str
    execution_mode: str
    status: str
    prompt_text: str
    grounded: bool
    mention_target_domain: bool
    citation_target_domain: bool
    response_artifact_uri: str | None
    response_text: str | None
    response_summary_json: dict | None
    top_cited_domain: str | None
    top_cited_url: str | None
    started_at: datetime | None
    completed_at: datetime | None
    error_code: str | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime


class PromptCitationRead(ORMModel):
    id: uuid.UUID
    prompt_run_id: uuid.UUID
    domain: str
    url: str | None
    title: str | None
    position: int
    source_type: str
    is_target_domain: bool
    metadata_json: dict | None
    created_at: datetime
    updated_at: datetime


class PromptMentionRead(ORMModel):
    id: uuid.UUID
    prompt_run_id: uuid.UUID
    domain: str
    mention_type: str
    is_target_domain: bool
    context_text: str | None
    created_at: datetime
    updated_at: datetime


class PromptVisibilityScoreRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    prompt_id: uuid.UUID
    engine_id: uuid.UUID
    locale_id: uuid.UUID | None
    run_count: int
    mention_rate: Decimal
    citation_rate: Decimal
    average_citation_position: Decimal | None
    visibility_score: Decimal
    top_cited_domain: str | None
    top_cited_url: str | None
    diagnostics_json: dict | None
    created_at: datetime
    updated_at: datetime


class EngineVisibilityScoreRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    engine_id: uuid.UUID
    prompt_count: int
    mention_rate: Decimal
    citation_rate: Decimal
    visibility_score: Decimal
    share_of_voice_json: dict | None
    diagnostics_json: dict | None
    created_at: datetime
    updated_at: datetime
