from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ai_seo_platform.api.dependencies import get_db
from ai_seo_platform.domains.project_control.schemas import APIEnvelope
from ai_seo_platform.domains.site_intelligence import service
from ai_seo_platform.domains.site_intelligence.schemas import (
    CrawlTargetRead,
    DiscoveredUrlRead,
    PageFetchAttemptRead,
    PageSnapshotRead,
    RenderArtifactRead,
    RobotsTxtSnapshotRead,
    SitemapArtifactRead,
)

router = APIRouter(tags=["site-intelligence"])


@router.get("/audits/{audit_id}/robots", response_model=APIEnvelope)
def get_audit_robots(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [RobotsTxtSnapshotRead.model_validate(item) for item in service.list_robots_snapshots(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/sitemaps", response_model=APIEnvelope)
def get_audit_sitemaps(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [SitemapArtifactRead.model_validate(item) for item in service.list_sitemap_artifacts(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/discovered-urls", response_model=APIEnvelope)
def get_discovered_urls(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [DiscoveredUrlRead.model_validate(item) for item in service.list_discovered_urls(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/crawl-targets", response_model=APIEnvelope)
def get_crawl_targets(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [CrawlTargetRead.model_validate(item) for item in service.list_crawl_targets(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/page-fetch-attempts", response_model=APIEnvelope)
def get_page_fetch_attempts(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PageFetchAttemptRead.model_validate(item) for item in service.list_page_fetch_attempts(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/page-snapshots", response_model=APIEnvelope)
def get_page_snapshots(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PageSnapshotRead.model_validate(item) for item in service.list_page_snapshots(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/audits/{audit_id}/renders", response_model=APIEnvelope)
def get_render_artifacts(audit_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [RenderArtifactRead.model_validate(item) for item in service.list_render_artifacts(db, audit_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})
