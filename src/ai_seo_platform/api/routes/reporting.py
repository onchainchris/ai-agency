from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ai_seo_platform.api.dependencies import get_db
from ai_seo_platform.domains.project_control.schemas import APIEnvelope
from ai_seo_platform.domains.reporting import service
from ai_seo_platform.domains.reporting.schemas import AuditReportArtifactRead, ProjectTrendSnapshotRead

router = APIRouter(tags=["reporting"])


@router.get("/audits/{audit_id}/reports", response_model=APIEnvelope)
def get_audit_reports(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [AuditReportArtifactRead.model_validate(item) for item in service.list_audit_reports(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/projects/{project_id}/trends", response_model=APIEnvelope)
def get_project_trends(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [ProjectTrendSnapshotRead.model_validate(item) for item in service.list_project_trends(db, project_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})
