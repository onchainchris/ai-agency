from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ai_seo_platform.api.dependencies import get_db
from ai_seo_platform.domains.optimization_engine import service
from ai_seo_platform.domains.optimization_engine.schemas import (
    AuditScorecardRead,
    DomainScoreRead,
    PageFeatureSetRead,
    PageIssueRead,
    PageScoreRead,
    RecommendationRead,
    ValidationPlanRead,
)
from ai_seo_platform.domains.project_control.schemas import APIEnvelope

router = APIRouter(tags=["optimization"])


@router.get("/audits/{audit_id}/page-features", response_model=APIEnvelope)
def get_page_features(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PageFeatureSetRead.model_validate(item) for item in service.list_page_features(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/page-issues", response_model=APIEnvelope)
def get_page_issues(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PageIssueRead.model_validate(item) for item in service.list_page_issues(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/page-scores", response_model=APIEnvelope)
def get_page_scores(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PageScoreRead.model_validate(item) for item in service.list_page_scores(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/domain-scores", response_model=APIEnvelope)
def get_domain_scores(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [DomainScoreRead.model_validate(item) for item in service.list_domain_scores(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/scorecard", response_model=APIEnvelope)
def get_audit_scorecard(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    scorecard = service.get_audit_scorecard(db, audit_id)
    return APIEnvelope(data=None if scorecard is None else AuditScorecardRead.model_validate(scorecard))


@router.get("/audits/{audit_id}/recommendations", response_model=APIEnvelope)
def get_recommendations(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [RecommendationRead.model_validate(item) for item in service.list_recommendations(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/validation-plans", response_model=APIEnvelope)
def get_validation_plans(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [ValidationPlanRead.model_validate(item) for item in service.list_validation_plans(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})
