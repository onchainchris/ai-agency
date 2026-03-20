from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class AuditCreate(BaseModel):
    audit_profile_id: uuid.UUID
    engine_ids: list[uuid.UUID] | None = None
    locale_ids: list[uuid.UUID] | None = None
    trigger_type: str = "manual"
    triggered_by_user_id: uuid.UUID | None = None


class AuditCommandAck(BaseModel):
    id: uuid.UUID
    type: str
    status: str
    submitted_at: datetime
    resource_id: uuid.UUID
    next_poll_url: str


class AuditRunRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    audit_profile_id: uuid.UUID
    status: str
    started_at: datetime | None
    completed_at: datetime | None
    trigger_type: str
    triggered_by_user_id: uuid.UUID | None
    scoring_model_version_id: uuid.UUID | None
    recommendation_rule_version_id: uuid.UUID | None
    validation_policy_version_id: uuid.UUID | None
    frozen_config_json: dict | None
    created_at: datetime
    updated_at: datetime


class AuditRunStatusEventRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    from_status: str | None
    to_status: str
    reason_code: str | None
    message: str | None
    created_at: datetime


class AuditStageCheckpointRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    stage: str
    status: str
    started_at: datetime | None
    completed_at: datetime | None
    expected_job_count: int
    completed_job_count: int
    failed_job_count: int
    warning_count: int
    checkpoint_payload_json: dict | None
    created_at: datetime
    updated_at: datetime


class AuditRunEngineRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    engine_id: uuid.UUID
    engine_config_id: uuid.UUID | None
    status: str
    created_at: datetime
    updated_at: datetime


class AuditRunLocaleRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    locale_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class JobExecutionRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID | None
    queue_name: str
    job_type: str
    target_entity_type: str | None
    target_entity_id: uuid.UUID | None
    idempotency_key: str
    attempt_number: int
    status: str
    started_at: datetime | None
    finished_at: datetime | None
    worker_id: str | None
    error_code: str | None
    error_message: str | None
    diagnostics_json: dict | None
    created_at: datetime
    updated_at: datetime


class RunWarningRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    stage: str
    severity: str
    code: str
    message: str
    entity_type: str | None
    entity_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime

