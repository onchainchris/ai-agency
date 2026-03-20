from __future__ import annotations

import uuid

from ai_seo_platform.db.session import SessionLocal
from ai_seo_platform.domains.audit_engine.service import get_audit
from ai_seo_platform.domains.site_intelligence.service import execute_crawl_target
from ai_seo_platform.workers.celery_app import celery_app
from ai_seo_platform.workers.dispatch import dispatch_crawl_target, dispatch_post_crawl_pipeline


@celery_app.task(name="site_intelligence.execute_crawl_target")
def execute_crawl_target_task(audit_run_id: str, crawl_target_id: str) -> str:
    db = SessionLocal()
    try:
        audit_uuid = uuid.UUID(audit_run_id)
        crawl_target_uuid = uuid.UUID(crawl_target_id)
        result = execute_crawl_target(
            db,
            audit_run_id=audit_uuid,
            crawl_target_id=crawl_target_uuid,
            worker_id="celery",
        )
        for new_target_id in result.created_target_ids:
            dispatch_crawl_target(audit_uuid, new_target_id)
        if get_audit(db, audit_uuid).status == "rendering":
            dispatch_post_crawl_pipeline(audit_uuid)
        return str(result.crawl_target_id)
    finally:
        db.close()
