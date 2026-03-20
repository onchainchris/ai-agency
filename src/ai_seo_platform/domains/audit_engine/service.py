from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ai_seo_platform.domains.audit_engine.constants import AUDIT_STAGES
from ai_seo_platform.domains.audit_engine.models import (
    AuditRun,
    AuditRunEngine,
    AuditRunLocale,
    AuditRunStatusEvent,
    AuditStageCheckpoint,
    JobExecution,
    RecommendationRuleVersion,
    RunWarning,
    ScoringModelVersion,
    ValidationPolicyVersion,
)
from ai_seo_platform.domains.audit_engine.schemas import AuditCreate
from ai_seo_platform.domains.project_control.models import (
    AuditProfile,
    CompetitorDomain,
    Engine,
    EngineConfig,
    Locale,
    Project,
    ProjectPromptBinding,
    TrackedDomain,
    Workspace,
)


def _get_or_404(model: type, db: Session, object_id: uuid.UUID):
    instance = db.get(model, object_id)
    if instance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{model.__name__} {object_id} not found",
        )
    return instance


def _get_active_version_id(db: Session, model: type) -> uuid.UUID | None:
    statement = select(model).where(model.status == "active").order_by(model.created_at.desc())
    record = db.scalar(statement)
    return None if record is None else record.id


def _resolve_engine_ids(db: Session, project: Project, payload: AuditCreate) -> list[uuid.UUID]:
    if payload.engine_ids:
        engines = []
        for engine_id in payload.engine_ids:
            _get_or_404(Engine, db, engine_id)
            engines.append(engine_id)
        return engines

    project_engine_ids = list(
        db.scalars(
            select(EngineConfig.engine_id)
            .where(
                EngineConfig.project_id == project.id,
                EngineConfig.workspace_id == project.workspace_id,
                EngineConfig.status == "active",
            )
            .order_by(EngineConfig.created_at.asc())
        )
    )
    if project_engine_ids:
        return project_engine_ids

    return list(db.scalars(select(Engine.id).where(Engine.status == "active").order_by(Engine.key.asc())))


def _resolve_locale_ids(db: Session, project: Project, payload: AuditCreate) -> list[uuid.UUID]:
    if payload.locale_ids:
        locales = []
        for locale_id in payload.locale_ids:
            _get_or_404(Locale, db, locale_id)
            locales.append(locale_id)
        return locales

    workspace_locale_id = db.scalar(
        select(Workspace.default_locale_id).where(Workspace.id == project.workspace_id)
    )
    if workspace_locale_id is not None:
        return [workspace_locale_id]

    first_locale = db.scalar(select(Locale.id).where(Locale.is_active.is_(True)).order_by(Locale.code.asc()))
    return [first_locale] if first_locale is not None else []


def _serialize_project_snapshot(
    db: Session,
    project: Project,
    audit_profile: AuditProfile,
    engine_ids: list[uuid.UUID],
    locale_ids: list[uuid.UUID],
) -> dict:
    tracked_domain_ids = list(
        db.scalars(select(TrackedDomain.id).where(TrackedDomain.project_id == project.id))
    )
    competitor_domain_ids = list(
        db.scalars(select(CompetitorDomain.id).where(CompetitorDomain.project_id == project.id))
    )
    prompt_library_ids = list(
        db.scalars(select(ProjectPromptBinding.prompt_library_id).where(ProjectPromptBinding.project_id == project.id))
    )
    return {
        "project_id": str(project.id),
        "workspace_id": str(project.workspace_id),
        "audit_profile_id": str(audit_profile.id),
        "tracked_domain_ids": [str(item) for item in tracked_domain_ids],
        "competitor_domain_ids": [str(item) for item in competitor_domain_ids],
        "prompt_library_ids": [str(item) for item in prompt_library_ids],
        "engine_ids": [str(item) for item in engine_ids],
        "locale_ids": [str(item) for item in locale_ids],
        "captured_at": datetime.now(UTC).isoformat(),
    }


def list_audits(db: Session, project_id: uuid.UUID) -> list[AuditRun]:
    _get_or_404(Project, db, project_id)
    return list(
        db.scalars(select(AuditRun).where(AuditRun.project_id == project_id).order_by(AuditRun.created_at.desc()))
    )


def get_audit(db: Session, audit_id: uuid.UUID) -> AuditRun:
    return _get_or_404(AuditRun, db, audit_id)


def enqueue_job_execution(
    db: Session,
    *,
    audit_run_id: uuid.UUID | None,
    queue_name: str,
    job_type: str,
    target_entity_type: str | None,
    target_entity_id: uuid.UUID | None,
    idempotency_key: str,
    attempt_number: int = 1,
    diagnostics_json: dict | None = None,
) -> JobExecution:
    existing = db.scalar(
        select(JobExecution).where(
            JobExecution.queue_name == queue_name,
            JobExecution.idempotency_key == idempotency_key,
            JobExecution.attempt_number == attempt_number,
        )
    )
    if existing is not None:
        return existing

    job = JobExecution(
        audit_run_id=audit_run_id,
        queue_name=queue_name,
        job_type=job_type,
        target_entity_type=target_entity_type,
        target_entity_id=target_entity_id,
        idempotency_key=idempotency_key,
        attempt_number=attempt_number,
        status="queued",
        diagnostics_json=diagnostics_json,
    )
    db.add(job)
    db.flush()
    return job


def mark_job_execution_started(db: Session, job: JobExecution, *, worker_id: str | None = None) -> JobExecution:
    job.status = "running"
    job.started_at = job.started_at or datetime.now(UTC)
    job.worker_id = worker_id
    db.add(job)
    db.flush()
    return job


def mark_job_execution_succeeded(
    db: Session,
    job: JobExecution,
    *,
    diagnostics_json: dict | None = None,
) -> JobExecution:
    job.status = "completed"
    job.finished_at = datetime.now(UTC)
    if diagnostics_json is not None:
        job.diagnostics_json = diagnostics_json
    db.add(job)
    db.flush()
    return job


def mark_job_execution_failed(
    db: Session,
    job: JobExecution,
    *,
    error_code: str,
    error_message: str,
    diagnostics_json: dict | None = None,
) -> JobExecution:
    job.status = "failed"
    job.finished_at = datetime.now(UTC)
    job.error_code = error_code
    job.error_message = error_message
    if diagnostics_json is not None:
        job.diagnostics_json = diagnostics_json
    db.add(job)
    db.flush()
    return job


def create_run_warning(
    db: Session,
    *,
    audit_run_id: uuid.UUID,
    stage: str,
    severity: str,
    code: str,
    message: str,
    entity_type: str | None = None,
    entity_id: uuid.UUID | None = None,
) -> RunWarning:
    warning = RunWarning(
        audit_run_id=audit_run_id,
        stage=stage,
        severity=severity,
        code=code,
        message=message,
        entity_type=entity_type,
        entity_id=entity_id,
    )
    db.add(warning)
    db.flush()
    return warning


def create_audit(db: Session, project_id: uuid.UUID, payload: AuditCreate) -> AuditRun:
    project = _get_or_404(Project, db, project_id)
    audit_profile = _get_or_404(AuditProfile, db, payload.audit_profile_id)
    if audit_profile.project_id != project.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Audit profile does not belong to the requested project",
        )

    engine_ids = _resolve_engine_ids(db, project, payload)
    locale_ids = _resolve_locale_ids(db, project, payload)

    run = AuditRun(
        project_id=project.id,
        audit_profile_id=audit_profile.id,
        status="planning",
        started_at=datetime.now(UTC),
        trigger_type=payload.trigger_type,
        triggered_by_user_id=payload.triggered_by_user_id,
        scoring_model_version_id=_get_active_version_id(db, ScoringModelVersion),
        recommendation_rule_version_id=_get_active_version_id(db, RecommendationRuleVersion),
        validation_policy_version_id=_get_active_version_id(db, ValidationPolicyVersion),
        frozen_config_json=_serialize_project_snapshot(db, project, audit_profile, engine_ids, locale_ids),
    )
    db.add(run)
    db.flush()

    for engine_id in engine_ids:
        engine_config_id = db.scalar(
            select(EngineConfig.id)
            .where(
                EngineConfig.project_id == project.id,
                EngineConfig.workspace_id == project.workspace_id,
                EngineConfig.engine_id == engine_id,
                EngineConfig.status == "active",
            )
            .order_by(EngineConfig.created_at.desc())
        )
        db.add(
            AuditRunEngine(
                audit_run_id=run.id,
                engine_id=engine_id,
                engine_config_id=engine_config_id,
                status="queued",
            )
        )

    for locale_id in locale_ids:
        db.add(AuditRunLocale(audit_run_id=run.id, locale_id=locale_id))

    db.add(
        AuditRunStatusEvent(
            audit_run_id=run.id,
            from_status=None,
            to_status="planning",
            reason_code="audit_created",
            message="Audit run created and queued for orchestration.",
        )
    )

    for index, stage in enumerate(AUDIT_STAGES):
        db.add(
            AuditStageCheckpoint(
                audit_run_id=run.id,
                stage=stage,
                status="running" if index == 0 else "pending",
                started_at=datetime.now(UTC) if index == 0 else None,
            )
        )

    enqueue_job_execution(
        db,
        audit_run_id=run.id,
        queue_name="general",
        job_type="audit.initialize",
        target_entity_type="audit_run",
        target_entity_id=run.id,
        idempotency_key=f"audit.initialize:{run.id}",
        diagnostics_json={"stage": "planning"},
    )

    db.commit()
    db.refresh(run)
    return run


def list_audit_timeline(db: Session, audit_id: uuid.UUID) -> list[AuditRunStatusEvent]:
    _get_or_404(AuditRun, db, audit_id)
    return list(
        db.scalars(
            select(AuditRunStatusEvent)
            .where(AuditRunStatusEvent.audit_run_id == audit_id)
            .order_by(AuditRunStatusEvent.created_at.asc())
        )
    )


def list_audit_stages(db: Session, audit_id: uuid.UUID) -> list[AuditStageCheckpoint]:
    _get_or_404(AuditRun, db, audit_id)
    return list(
        db.scalars(
            select(AuditStageCheckpoint)
            .where(AuditStageCheckpoint.audit_run_id == audit_id)
            .order_by(AuditStageCheckpoint.created_at.asc())
        )
    )


def list_audit_jobs(db: Session, audit_id: uuid.UUID) -> list[JobExecution]:
    _get_or_404(AuditRun, db, audit_id)
    return list(
        db.scalars(
            select(JobExecution)
            .where(JobExecution.audit_run_id == audit_id)
            .order_by(JobExecution.created_at.asc())
        )
    )


def list_audit_warnings(db: Session, audit_id: uuid.UUID) -> list[RunWarning]:
    _get_or_404(AuditRun, db, audit_id)
    return list(
        db.scalars(
            select(RunWarning)
            .where(RunWarning.audit_run_id == audit_id)
            .order_by(RunWarning.created_at.asc())
        )
    )


def cancel_audit(db: Session, audit_id: uuid.UUID) -> AuditRun:
    run = _get_or_404(AuditRun, db, audit_id)
    if run.status in {"completed", "partial_completed", "failed", "cancelled"}:
        return run

    previous = run.status
    run.status = "cancelled"
    run.completed_at = datetime.now(UTC)
    db.add(
        AuditRunStatusEvent(
            audit_run_id=run.id,
            from_status=previous,
            to_status="cancelled",
            reason_code="user_cancelled",
            message="Audit run cancelled.",
        )
    )
    db.commit()
    db.refresh(run)
    return run


def retry_audit(db: Session, audit_id: uuid.UUID) -> AuditRun:
    original = _get_or_404(AuditRun, db, audit_id)
    payload = AuditCreate(
        audit_profile_id=original.audit_profile_id,
        engine_ids=[
            item.engine_id
            for item in db.scalars(select(AuditRunEngine).where(AuditRunEngine.audit_run_id == audit_id))
        ],
        locale_ids=[
            item.locale_id
            for item in db.scalars(select(AuditRunLocale).where(AuditRunLocale.audit_run_id == audit_id))
        ],
        trigger_type="retry",
        triggered_by_user_id=original.triggered_by_user_id,
    )
    return create_audit(db, original.project_id, payload)


def run_audit_inline(db: Session, audit_id: uuid.UUID) -> AuditRun:
    from ai_seo_platform.domains.optimization_engine.service import run_post_crawl_pipeline
    from ai_seo_platform.domains.site_intelligence.models import CrawlTarget
    from ai_seo_platform.domains.site_intelligence.service import execute_crawl_target, plan_discovery

    run = get_audit(db, audit_id)
    if run.status == "planning":
        plan_discovery(db, audit_id)
        advance_audit_stage(
            db,
            audit_id=audit_id,
            from_stage="planning",
            to_stage="discovering",
            run_status="discovering",
            message="Audit planning completed and discovery targets were queued.",
        )
        run = get_audit(db, audit_id)

    while run.status in {"discovering", "crawling"}:
        target = db.scalar(
            select(CrawlTarget)
            .where(CrawlTarget.audit_run_id == audit_id, CrawlTarget.status == "queued")
            .order_by(CrawlTarget.priority_score.asc(), CrawlTarget.created_at.asc())
        )
        if target is None:
            break
        execute_crawl_target(db, audit_run_id=audit_id, crawl_target_id=target.id, worker_id="inline")
        run = get_audit(db, audit_id)

    if run.status in {"rendering", "extracting_features", "running_prompts", "scoring", "generating_optimization", "materializing_reports"}:
        run_post_crawl_pipeline(db, audit_id)

    return get_audit(db, audit_id)


def advance_audit_stage(
    db: Session,
    audit_id: uuid.UUID,
    from_stage: str,
    to_stage: str | None,
    run_status: str,
    message: str,
) -> AuditRun:
    run = _get_or_404(AuditRun, db, audit_id)
    current = db.scalar(
        select(AuditStageCheckpoint).where(
            AuditStageCheckpoint.audit_run_id == audit_id,
            AuditStageCheckpoint.stage == from_stage,
        )
    )
    if current is None:
        raise HTTPException(status_code=404, detail=f"Stage checkpoint {from_stage} not found")

    current.status = "completed" if to_stage is not None else run_status
    current.completed_at = datetime.now(UTC)

    if to_stage is not None:
        next_stage = db.scalar(
            select(AuditStageCheckpoint).where(
                AuditStageCheckpoint.audit_run_id == audit_id,
                AuditStageCheckpoint.stage == to_stage,
            )
        )
        if next_stage is not None:
            next_stage.status = "running"
            next_stage.started_at = next_stage.started_at or datetime.now(UTC)

    previous = run.status
    run.status = run_status
    if run_status in {"completed", "partial_completed", "failed", "cancelled"}:
        run.completed_at = datetime.now(UTC)

    db.add(
        AuditRunStatusEvent(
            audit_run_id=run.id,
            from_status=previous,
            to_status=run_status,
            reason_code="stage_advanced",
            message=message,
        )
    )
    db.commit()
    db.refresh(run)
    return run
