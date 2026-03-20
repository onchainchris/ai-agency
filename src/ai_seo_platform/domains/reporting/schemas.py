from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class AuditReportArtifactRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    report_type: str
    format: str
    status: str
    artifact_uri: str | None
    title: str
    summary_text: str | None
    report_payload_json: dict | None
    generated_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ProjectTrendSnapshotRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    audit_run_id: uuid.UUID
    overall_score: str | None
    visibility_score: str | None
    issue_count: int
    recommendation_count: int
    page_count: int
    snapshot_payload_json: dict | None
    created_at: datetime
    updated_at: datetime
