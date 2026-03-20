from __future__ import annotations

import uuid

from ai_seo_platform.core.settings import get_settings


def dispatch_audit_initialize(audit_run_id: uuid.UUID) -> bool:
    settings = get_settings()
    if settings.worker_dispatch_mode != "celery":
        return False

    from ai_seo_platform.workers.tasks.audits import initialize_audit_task

    initialize_audit_task.delay(str(audit_run_id))
    return True


def dispatch_crawl_target(audit_run_id: uuid.UUID, crawl_target_id: uuid.UUID) -> bool:
    settings = get_settings()
    if settings.worker_dispatch_mode != "celery":
        return False

    from ai_seo_platform.workers.tasks.site_intelligence import execute_crawl_target_task

    execute_crawl_target_task.delay(str(audit_run_id), str(crawl_target_id))
    return True


def dispatch_post_crawl_pipeline(audit_run_id: uuid.UUID) -> bool:
    settings = get_settings()
    if settings.worker_dispatch_mode != "celery":
        return False

    from ai_seo_platform.workers.tasks.optimization import run_post_crawl_pipeline_task

    run_post_crawl_pipeline_task.delay(str(audit_run_id))
    return True


def dispatch_full_audit_pipeline(audit_run_id: uuid.UUID) -> bool:
    return dispatch_post_crawl_pipeline(audit_run_id)
