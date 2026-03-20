from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ai_seo_platform.domains.project_control.models import (
    AuditProfile,
    CompetitorDomain,
    Engine,
    EngineConfig,
    Locale,
    Project,
    Prompt,
    PromptCluster,
    PromptLibrary,
    Schedule,
    TrackedDomain,
    User,
    Workspace,
    WorkspaceMembership,
)
from ai_seo_platform.domains.project_control.schemas import (
    AuditProfileCreate,
    AuditProfileUpdate,
    CompetitorDomainCreate,
    CompetitorDomainUpdate,
    EngineConfigCreate,
    EngineConfigUpdate,
    ProjectCreate,
    ProjectUpdate,
    PromptClusterCreate,
    PromptCreate,
    PromptLibraryCreate,
    PromptLibraryUpdate,
    ScheduleCreate,
    ScheduleUpdate,
    TrackedDomainCreate,
    TrackedDomainUpdate,
)


def _get_or_404(model: type, db: Session, object_id: uuid.UUID):
    instance = db.get(model, object_id)
    if instance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{model.__name__} {object_id} not found",
        )
    return instance


def list_workspaces(db: Session) -> list[Workspace]:
    return list(db.scalars(select(Workspace).order_by(Workspace.created_at.asc())))


def list_workspace_memberships(db: Session, workspace_id: uuid.UUID) -> list[WorkspaceMembership]:
    _get_or_404(Workspace, db, workspace_id)
    return list(
        db.scalars(
            select(WorkspaceMembership)
            .where(WorkspaceMembership.workspace_id == workspace_id)
            .order_by(WorkspaceMembership.joined_at.asc())
        )
    )


def list_workspace_roles() -> list[str]:
    return ["workspace_admin", "operator", "analyst", "viewer"]


def list_locales(db: Session) -> list[Locale]:
    return list(db.scalars(select(Locale).order_by(Locale.code.asc())))


def list_engines(db: Session) -> list[Engine]:
    return list(db.scalars(select(Engine).order_by(Engine.key.asc())))


def list_projects(db: Session) -> list[Project]:
    return list(db.scalars(select(Project).order_by(Project.created_at.desc())))


def get_project(db: Session, project_id: uuid.UUID) -> Project:
    return _get_or_404(Project, db, project_id)


def create_project(db: Session, payload: ProjectCreate) -> Project:
    _get_or_404(Workspace, db, payload.workspace_id)
    project = Project(**payload.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_project(db: Session, project_id: uuid.UUID, payload: ProjectUpdate) -> Project:
    project = _get_or_404(Project, db, project_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, key, value)
    db.commit()
    db.refresh(project)
    return project


def list_tracked_domains(db: Session, project_id: uuid.UUID) -> list[TrackedDomain]:
    _get_or_404(Project, db, project_id)
    return list(
        db.scalars(
            select(TrackedDomain)
            .where(TrackedDomain.project_id == project_id)
            .order_by(TrackedDomain.created_at.asc())
        )
    )


def create_tracked_domain(db: Session, project_id: uuid.UUID, payload: TrackedDomainCreate) -> TrackedDomain:
    project = _get_or_404(Project, db, project_id)
    domain = TrackedDomain(
        project_id=project_id,
        host=payload.host,
        scheme=payload.scheme,
        is_primary=payload.is_primary,
        normalized_domain=payload.host.lower(),
        notes=payload.notes,
    )
    db.add(domain)
    db.flush()

    if payload.is_primary:
        project.primary_domain_id = domain.id

    db.commit()
    db.refresh(domain)
    return domain


def update_tracked_domain(db: Session, domain_id: uuid.UUID, payload: TrackedDomainUpdate) -> TrackedDomain:
    domain = _get_or_404(TrackedDomain, db, domain_id)
    changes = payload.model_dump(exclude_unset=True)
    if "host" in changes and changes["host"] is not None:
        changes["normalized_domain"] = changes["host"].lower()
    for key, value in changes.items():
        setattr(domain, key, value)
    if payload.is_primary:
        project = _get_or_404(Project, db, domain.project_id)
        project.primary_domain_id = domain.id
    db.commit()
    db.refresh(domain)
    return domain


def list_competitor_domains(db: Session, project_id: uuid.UUID) -> list[CompetitorDomain]:
    _get_or_404(Project, db, project_id)
    return list(
        db.scalars(
            select(CompetitorDomain)
            .where(CompetitorDomain.project_id == project_id)
            .order_by(CompetitorDomain.priority.asc(), CompetitorDomain.created_at.asc())
        )
    )


def create_competitor_domain(
    db: Session, project_id: uuid.UUID, payload: CompetitorDomainCreate
) -> CompetitorDomain:
    _get_or_404(Project, db, project_id)
    competitor = CompetitorDomain(project_id=project_id, **payload.model_dump())
    db.add(competitor)
    db.commit()
    db.refresh(competitor)
    return competitor


def update_competitor_domain(
    db: Session, competitor_id: uuid.UUID, payload: CompetitorDomainUpdate
) -> CompetitorDomain:
    competitor = _get_or_404(CompetitorDomain, db, competitor_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(competitor, key, value)
    db.commit()
    db.refresh(competitor)
    return competitor


def list_prompt_libraries(db: Session, project_id: uuid.UUID) -> list[PromptLibrary]:
    _get_or_404(Project, db, project_id)
    return list(
        db.scalars(
            select(PromptLibrary)
            .where(PromptLibrary.project_id == project_id)
            .order_by(PromptLibrary.created_at.asc())
        )
    )


def create_prompt_library(db: Session, project_id: uuid.UUID, payload: PromptLibraryCreate) -> PromptLibrary:
    _get_or_404(Project, db, project_id)
    library = PromptLibrary(project_id=project_id, **payload.model_dump())
    db.add(library)
    db.commit()
    db.refresh(library)
    return library


def get_prompt_library(db: Session, library_id: uuid.UUID) -> PromptLibrary:
    return _get_or_404(PromptLibrary, db, library_id)


def update_prompt_library(db: Session, library_id: uuid.UUID, payload: PromptLibraryUpdate) -> PromptLibrary:
    library = _get_or_404(PromptLibrary, db, library_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(library, key, value)
    db.commit()
    db.refresh(library)
    return library


def create_prompt_cluster(db: Session, library_id: uuid.UUID, payload: PromptClusterCreate) -> PromptCluster:
    _get_or_404(PromptLibrary, db, library_id)
    cluster = PromptCluster(prompt_library_id=library_id, **payload.model_dump())
    db.add(cluster)
    db.commit()
    db.refresh(cluster)
    return cluster


def list_prompt_clusters(db: Session, library_id: uuid.UUID) -> list[PromptCluster]:
    _get_or_404(PromptLibrary, db, library_id)
    return list(
        db.scalars(
            select(PromptCluster)
            .where(PromptCluster.prompt_library_id == library_id)
            .order_by(PromptCluster.created_at.asc())
        )
    )


def create_prompt(db: Session, library_id: uuid.UUID, payload: PromptCreate) -> Prompt:
    cluster = _get_or_404(PromptCluster, db, payload.prompt_cluster_id)
    if cluster.prompt_library_id != library_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prompt cluster does not belong to the requested library",
        )
    prompt = Prompt(prompt_library_id=library_id, **payload.model_dump())
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return prompt


def list_prompts(db: Session, library_id: uuid.UUID) -> list[Prompt]:
    _get_or_404(PromptLibrary, db, library_id)
    return list(
        db.scalars(select(Prompt).where(Prompt.prompt_library_id == library_id).order_by(Prompt.created_at.asc()))
    )


def list_audit_profiles(db: Session, project_id: uuid.UUID) -> list[AuditProfile]:
    _get_or_404(Project, db, project_id)
    return list(
        db.scalars(
            select(AuditProfile)
            .where(AuditProfile.project_id == project_id)
            .order_by(AuditProfile.created_at.asc())
        )
    )


def create_audit_profile(db: Session, project_id: uuid.UUID, payload: AuditProfileCreate) -> AuditProfile:
    _get_or_404(Project, db, project_id)
    profile = AuditProfile(project_id=project_id, **payload.model_dump())
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def get_audit_profile(db: Session, profile_id: uuid.UUID) -> AuditProfile:
    return _get_or_404(AuditProfile, db, profile_id)


def update_audit_profile(db: Session, profile_id: uuid.UUID, payload: AuditProfileUpdate) -> AuditProfile:
    profile = _get_or_404(AuditProfile, db, profile_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile


def list_engine_configs(db: Session, project_id: uuid.UUID) -> list[EngineConfig]:
    project = _get_or_404(Project, db, project_id)
    return list(
        db.scalars(
            select(EngineConfig)
            .where(
                EngineConfig.project_id == project_id,
                EngineConfig.workspace_id == project.workspace_id,
            )
            .order_by(EngineConfig.created_at.asc())
        )
    )


def create_engine_config(
    db: Session, project_id: uuid.UUID, payload: EngineConfigCreate
) -> EngineConfig:
    project = _get_or_404(Project, db, project_id)
    _get_or_404(Workspace, db, payload.workspace_id)
    _get_or_404(Engine, db, payload.engine_id)
    if payload.workspace_id != project.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace does not match the project's workspace",
        )
    config = EngineConfig(project_id=project_id, **payload.model_dump())
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


def update_engine_config(
    db: Session, engine_config_id: uuid.UUID, payload: EngineConfigUpdate
) -> EngineConfig:
    config = _get_or_404(EngineConfig, db, engine_config_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(config, key, value)
    db.commit()
    db.refresh(config)
    return config


def list_schedules(db: Session, project_id: uuid.UUID) -> list[Schedule]:
    _get_or_404(Project, db, project_id)
    return list(
        db.scalars(
            select(Schedule)
            .where(Schedule.project_id == project_id)
            .order_by(Schedule.created_at.asc())
        )
    )


def create_schedule(db: Session, project_id: uuid.UUID, payload: ScheduleCreate) -> Schedule:
    profile = _get_or_404(AuditProfile, db, payload.audit_profile_id)
    if profile.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Audit profile does not belong to the requested project",
        )
    schedule = Schedule(project_id=project_id, **payload.model_dump())
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


def update_schedule(db: Session, schedule_id: uuid.UUID, payload: ScheduleUpdate) -> Schedule:
    schedule = _get_or_404(Schedule, db, schedule_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(schedule, key, value)
    db.commit()
    db.refresh(schedule)
    return schedule
