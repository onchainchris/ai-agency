from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ai_seo_platform.api.dependencies import get_db
from ai_seo_platform.domains.audit_engine import service
from ai_seo_platform.domains.audit_engine.schemas import (
    AuditCommandAck,
    AuditCreate,
    AuditRunRead,
    AuditRunStatusEventRead,
    AuditStageCheckpointRead,
    JobExecutionRead,
    RunWarningRead,
)
from ai_seo_platform.domains.project_control.schemas import APIEnvelope
from ai_seo_platform.workers.dispatch import dispatch_audit_initialize

router = APIRouter(tags=["audits"])


@router.get("/projects/{project_id}/audits", response_model=APIEnvelope)
def list_audits(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [AuditRunRead.model_validate(item) for item in service.list_audits(db, project_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/projects/{project_id}/audits", response_model=AuditCommandAck, status_code=202)
def create_audit(project_id: uuid.UUID, payload: AuditCreate, db: Session = Depends(get_db)) -> AuditCommandAck:
    run = service.create_audit(db, project_id, payload)
    dispatch_audit_initialize(run.id)
    return AuditCommandAck(
        id=run.id,
        type="audit_run",
        status=run.status,
        submitted_at=run.created_at,
        resource_id=run.id,
        next_poll_url=f"/v1/audits/{run.id}",
    )


@router.get("/audits/{audit_id}", response_model=APIEnvelope)
def get_audit(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    run = service.get_audit(db, audit_id)
    return APIEnvelope(data=AuditRunRead.model_validate(run))


@router.get("/audits/{audit_id}/timeline", response_model=APIEnvelope)
def get_audit_timeline(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [AuditRunStatusEventRead.model_validate(item) for item in service.list_audit_timeline(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/stages", response_model=APIEnvelope)
def get_audit_stages(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [AuditStageCheckpointRead.model_validate(item) for item in service.list_audit_stages(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/jobs", response_model=APIEnvelope)
def get_audit_jobs(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [JobExecutionRead.model_validate(item) for item in service.list_audit_jobs(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/warnings", response_model=APIEnvelope)
def get_audit_warnings(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [RunWarningRead.model_validate(item) for item in service.list_audit_warnings(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/audits/{audit_id}/cancel", response_model=APIEnvelope)
def cancel_audit(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    run = service.cancel_audit(db, audit_id)
    return APIEnvelope(data=AuditRunRead.model_validate(run))


@router.post("/audits/{audit_id}/retry", response_model=AuditCommandAck, status_code=202)
def retry_audit(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> AuditCommandAck:
    run = service.retry_audit(db, audit_id)
    dispatch_audit_initialize(run.id)
    return AuditCommandAck(
        id=run.id,
        type="audit_run",
        status=run.status,
        submitted_at=run.created_at,
        resource_id=run.id,
        next_poll_url=f"/v1/audits/{run.id}",
    )


@router.post("/audits/{audit_id}/run-now", response_model=APIEnvelope)
def run_audit_now(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    run = service.run_audit_inline(db, audit_id)
    return APIEnvelope(data=AuditRunRead.model_validate(run))
