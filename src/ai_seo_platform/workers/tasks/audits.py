from __future__ import annotations

import uuid

from ai_seo_platform.db.session import SessionLocal
from ai_seo_platform.domains.audit_engine.service import advance_audit_stage
from ai_seo_platform.domains.site_intelligence.service import plan_discovery
from ai_seo_platform.workers.celery_app import celery_app
from ai_seo_platform.workers.dispatch import dispatch_crawl_target


@celery_app.task(name="audit.initialize")
def initialize_audit_task(audit_run_id: str) -> str:
    db = SessionLocal()
    try:
        audit_uuid = uuid.UUID(audit_run_id)
        plan = plan_discovery(db, audit_uuid)
        for crawl_target_id in plan.created_target_ids:
            dispatch_crawl_target(audit_uuid, crawl_target_id)

        run = advance_audit_stage(
            db,
            audit_id=audit_uuid,
            from_stage="planning",
            to_stage="discovering",
            run_status="discovering",
            message="Audit planning completed and discovery targets were queued.",
        )
        return str(run.id)
    finally:
        db.close()
