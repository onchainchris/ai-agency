from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ai_seo_platform.api.dependencies import get_db
from ai_seo_platform.domains.project_control import service
from ai_seo_platform.domains.project_control.schemas import (
    APIEnvelope,
    AuditProfileCreate,
    AuditProfileRead,
    AuditProfileUpdate,
    CompetitorDomainCreate,
    CompetitorDomainRead,
    CompetitorDomainUpdate,
    EngineConfigCreate,
    EngineConfigRead,
    EngineConfigUpdate,
    EngineRead,
    LocaleRead,
    ProjectCreate,
    ProjectRead,
    ProjectUpdate,
    PromptClusterCreate,
    PromptClusterRead,
    PromptCreate,
    PromptLibraryCreate,
    PromptLibraryRead,
    PromptLibraryUpdate,
    PromptRead,
    ScheduleCreate,
    ScheduleRead,
    ScheduleUpdate,
    TrackedDomainCreate,
    TrackedDomainRead,
    TrackedDomainUpdate,
    WorkspaceMembershipRead,
    WorkspaceRead,
)

router = APIRouter(tags=["project-control"])


@router.get("/workspaces", response_model=APIEnvelope)
def list_workspaces(db: Session = Depends(get_db)) -> APIEnvelope:
    items = [WorkspaceRead.model_validate(item) for item in service.list_workspaces(db)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/workspaces/{workspace_id}/members", response_model=APIEnvelope)
def list_workspace_members(
    workspace_id: uuid.UUID, db: Session = Depends(get_db)
) -> APIEnvelope:
    items = [
        WorkspaceMembershipRead.model_validate(item)
        for item in service.list_workspace_memberships(db, workspace_id)
    ]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/workspaces/{workspace_id}/roles", response_model=APIEnvelope)
def list_workspace_roles(workspace_id: uuid.UUID) -> APIEnvelope:
    return APIEnvelope(
        data=service.list_workspace_roles(),
        meta={"workspace_id": str(workspace_id)},
    )


@router.get("/locales", response_model=APIEnvelope)
def list_locales(db: Session = Depends(get_db)) -> APIEnvelope:
    items = [LocaleRead.model_validate(item) for item in service.list_locales(db)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/engines", response_model=APIEnvelope)
def list_engines(db: Session = Depends(get_db)) -> APIEnvelope:
    items = [EngineRead.model_validate(item) for item in service.list_engines(db)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/projects", response_model=APIEnvelope)
def list_projects(db: Session = Depends(get_db)) -> APIEnvelope:
    items = [ProjectRead.model_validate(item) for item in service.list_projects(db)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.get("/projects/{project_id}", response_model=APIEnvelope)
def get_project(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    project = service.get_project(db, project_id)
    return APIEnvelope(data=ProjectRead.model_validate(project))


@router.post("/projects", response_model=APIEnvelope, status_code=201)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)) -> APIEnvelope:
    project = service.create_project(db, payload)
    return APIEnvelope(data=ProjectRead.model_validate(project))


@router.patch("/projects/{project_id}", response_model=APIEnvelope)
def update_project(
    project_id: uuid.UUID, payload: ProjectUpdate, db: Session = Depends(get_db)
) -> APIEnvelope:
    project = service.update_project(db, project_id, payload)
    return APIEnvelope(data=ProjectRead.model_validate(project))


@router.get("/projects/{project_id}/domains", response_model=APIEnvelope)
def list_domains(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [TrackedDomainRead.model_validate(item) for item in service.list_tracked_domains(db, project_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/projects/{project_id}/domains", response_model=APIEnvelope, status_code=201)
def create_domain(
    project_id: uuid.UUID, payload: TrackedDomainCreate, db: Session = Depends(get_db)
) -> APIEnvelope:
    domain = service.create_tracked_domain(db, project_id, payload)
    return APIEnvelope(data=TrackedDomainRead.model_validate(domain))


@router.patch("/domains/{domain_id}", response_model=APIEnvelope)
def update_domain(
    domain_id: uuid.UUID, payload: TrackedDomainUpdate, db: Session = Depends(get_db)
) -> APIEnvelope:
    domain = service.update_tracked_domain(db, domain_id, payload)
    return APIEnvelope(data=TrackedDomainRead.model_validate(domain))


@router.get("/projects/{project_id}/competitors", response_model=APIEnvelope)
def list_competitors(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [
        CompetitorDomainRead.model_validate(item)
        for item in service.list_competitor_domains(db, project_id)
    ]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/projects/{project_id}/competitors", response_model=APIEnvelope, status_code=201)
def create_competitor(
    project_id: uuid.UUID, payload: CompetitorDomainCreate, db: Session = Depends(get_db)
) -> APIEnvelope:
    competitor = service.create_competitor_domain(db, project_id, payload)
    return APIEnvelope(data=CompetitorDomainRead.model_validate(competitor))


@router.patch("/competitors/{competitor_id}", response_model=APIEnvelope)
def update_competitor(
    competitor_id: uuid.UUID, payload: CompetitorDomainUpdate, db: Session = Depends(get_db)
) -> APIEnvelope:
    competitor = service.update_competitor_domain(db, competitor_id, payload)
    return APIEnvelope(data=CompetitorDomainRead.model_validate(competitor))


@router.get("/projects/{project_id}/prompt-libraries", response_model=APIEnvelope)
def list_prompt_libraries(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [
        PromptLibraryRead.model_validate(item)
        for item in service.list_prompt_libraries(db, project_id)
    ]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/projects/{project_id}/prompt-libraries", response_model=APIEnvelope, status_code=201)
def create_prompt_library(
    project_id: uuid.UUID, payload: PromptLibraryCreate, db: Session = Depends(get_db)
) -> APIEnvelope:
    library = service.create_prompt_library(db, project_id, payload)
    return APIEnvelope(data=PromptLibraryRead.model_validate(library))


@router.get("/prompt-libraries/{library_id}", response_model=APIEnvelope)
def get_prompt_library(library_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    library = service.get_prompt_library(db, library_id)
    return APIEnvelope(data=PromptLibraryRead.model_validate(library))


@router.patch("/prompt-libraries/{library_id}", response_model=APIEnvelope)
def update_prompt_library(
    library_id: uuid.UUID, payload: PromptLibraryUpdate, db: Session = Depends(get_db)
) -> APIEnvelope:
    library = service.update_prompt_library(db, library_id, payload)
    return APIEnvelope(data=PromptLibraryRead.model_validate(library))


@router.get("/prompt-libraries/{library_id}/prompt-clusters", response_model=APIEnvelope)
def list_prompt_clusters(library_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [
        PromptClusterRead.model_validate(item)
        for item in service.list_prompt_clusters(db, library_id)
    ]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/prompt-libraries/{library_id}/prompt-clusters", response_model=APIEnvelope, status_code=201)
def create_prompt_cluster(
    library_id: uuid.UUID, payload: PromptClusterCreate, db: Session = Depends(get_db)
) -> APIEnvelope:
    cluster = service.create_prompt_cluster(db, library_id, payload)
    return APIEnvelope(data=PromptClusterRead.model_validate(cluster))


@router.get("/prompt-libraries/{library_id}/prompts", response_model=APIEnvelope)
def list_prompts(library_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [PromptRead.model_validate(item) for item in service.list_prompts(db, library_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/prompt-libraries/{library_id}/prompts", response_model=APIEnvelope, status_code=201)
def create_prompt(
    library_id: uuid.UUID, payload: PromptCreate, db: Session = Depends(get_db)
) -> APIEnvelope:
    prompt = service.create_prompt(db, library_id, payload)
    return APIEnvelope(data=PromptRead.model_validate(prompt))


@router.get("/projects/{project_id}/audit-profiles", response_model=APIEnvelope)
def list_audit_profiles(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [
        AuditProfileRead.model_validate(item)
        for item in service.list_audit_profiles(db, project_id)
    ]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/projects/{project_id}/audit-profiles", response_model=APIEnvelope, status_code=201)
def create_audit_profile(
    project_id: uuid.UUID, payload: AuditProfileCreate, db: Session = Depends(get_db)
) -> APIEnvelope:
    profile = service.create_audit_profile(db, project_id, payload)
    return APIEnvelope(data=AuditProfileRead.model_validate(profile))


@router.get("/audit-profiles/{profile_id}", response_model=APIEnvelope)
def get_audit_profile(profile_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    profile = service.get_audit_profile(db, profile_id)
    return APIEnvelope(data=AuditProfileRead.model_validate(profile))


@router.patch("/audit-profiles/{profile_id}", response_model=APIEnvelope)
def update_audit_profile(
    profile_id: uuid.UUID, payload: AuditProfileUpdate, db: Session = Depends(get_db)
) -> APIEnvelope:
    profile = service.update_audit_profile(db, profile_id, payload)
    return APIEnvelope(data=AuditProfileRead.model_validate(profile))


@router.get("/projects/{project_id}/engine-configs", response_model=APIEnvelope)
def list_engine_configs(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [
        EngineConfigRead.model_validate(item)
        for item in service.list_engine_configs(db, project_id)
    ]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/projects/{project_id}/engine-configs", response_model=APIEnvelope, status_code=201)
def create_engine_config(
    project_id: uuid.UUID, payload: EngineConfigCreate, db: Session = Depends(get_db)
) -> APIEnvelope:
    config = service.create_engine_config(db, project_id, payload)
    return APIEnvelope(data=EngineConfigRead.model_validate(config))


@router.patch("/engine-configs/{engine_config_id}", response_model=APIEnvelope)
def update_engine_config(
    engine_config_id: uuid.UUID, payload: EngineConfigUpdate, db: Session = Depends(get_db)
) -> APIEnvelope:
    config = service.update_engine_config(db, engine_config_id, payload)
    return APIEnvelope(data=EngineConfigRead.model_validate(config))


@router.get("/projects/{project_id}/schedules", response_model=APIEnvelope)
def list_schedules(project_id: uuid.UUID, db: Session = Depends(get_db)) -> APIEnvelope:
    items = [ScheduleRead.model_validate(item) for item in service.list_schedules(db, project_id)]
    return APIEnvelope(data=items, meta={"count": len(items)})


@router.post("/projects/{project_id}/schedules", response_model=APIEnvelope, status_code=201)
def create_schedule(
    project_id: uuid.UUID, payload: ScheduleCreate, db: Session = Depends(get_db)
) -> APIEnvelope:
    schedule = service.create_schedule(db, project_id, payload)
    return APIEnvelope(data=ScheduleRead.model_validate(schedule))


@router.patch("/schedules/{schedule_id}", response_model=APIEnvelope)
def update_schedule(
    schedule_id: uuid.UUID, payload: ScheduleUpdate, db: Session = Depends(get_db)
) -> APIEnvelope:
    schedule = service.update_schedule(db, schedule_id, payload)
    return APIEnvelope(data=ScheduleRead.model_validate(schedule))
