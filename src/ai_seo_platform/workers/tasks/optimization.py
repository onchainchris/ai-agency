from __future__ import annotations

import uuid

from ai_seo_platform.db.session import SessionLocal
from ai_seo_platform.domains.optimization_engine.service import run_post_crawl_pipeline
from ai_seo_platform.workers.celery_app import celery_app


@celery_app.task(name="audit.run_post_crawl_pipeline")
def run_post_crawl_pipeline_task(audit_run_id: str) -> str:
    db = SessionLocal()
    try:
        audit_uuid = uuid.UUID(audit_run_id)
        run_post_crawl_pipeline(db, audit_uuid)
        return audit_run_id
    finally:
        db.close()
