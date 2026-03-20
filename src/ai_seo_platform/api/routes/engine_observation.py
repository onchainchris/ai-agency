from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ai_seo_platform.api.dependencies import get_db
from ai_seo_platform.domains.engine_observation import service
from ai_seo_platform.domains.engine_observation.schemas import (
    EngineVisibilityScoreRead,
    PromptCitationRead,
    PromptMentionRead,
    PromptRunRead,
    PromptVisibilityScoreRead,
)
from ai_seo_platform.domains.project_control.schemas import APIEnvelope

router = APIRouter(tags=["engine-observation"])


@router.get("/audits/{audit_id}/prompt-runs", response_model=APIEnvelope)
def get_prompt_runs(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PromptRunRead.model_validate(item) for item in service.list_prompt_runs(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/prompt-runs/{prompt_run_id}", response_model=APIEnvelope)
def get_prompt_run(prompt_run_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    item = service.get_prompt_run(db, prompt_run_id)
    return APIEnvelope(data=PromptRunRead.model_validate(item))


@router.get("/prompt-runs/{prompt_run_id}/citations", response_model=APIEnvelope)
def get_prompt_run_citations(prompt_run_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PromptCitationRead.model_validate(item) for item in service.list_citations_for_prompt_run(db, prompt_run_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/prompt-citations", response_model=APIEnvelope)
def get_prompt_citations(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PromptCitationRead.model_validate(item) for item in service.list_prompt_citations(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/prompt-mentions", response_model=APIEnvelope)
def get_prompt_mentions(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PromptMentionRead.model_validate(item) for item in service.list_prompt_mentions(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/prompt-visibility", response_model=APIEnvelope)
def get_prompt_visibility(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PromptVisibilityScoreRead.model_validate(item) for item in service.list_prompt_visibility_scores(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/engine-visibility", response_model=APIEnvelope)
def get_engine_visibility(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [EngineVisibilityScoreRead.model_validate(item) for item in service.list_engine_visibility_scores(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})
