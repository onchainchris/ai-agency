from fastapi import APIRouter

from ai_seo_platform.api.routes.audits import router as audit_router
from ai_seo_platform.api.routes.engine_observation import router as engine_observation_router
from ai_seo_platform.api.routes.optimization import router as optimization_router
from ai_seo_platform.api.routes.project_control import router as project_control_router
from ai_seo_platform.api.routes.reporting import router as reporting_router
from ai_seo_platform.api.routes.site_intelligence import router as site_intelligence_router

router = APIRouter()


@router.get("/health", tags=["health"])
def api_healthcheck() -> dict[str, str]:
    return {"status": "ok", "scope": "api"}


router.include_router(project_control_router)
router.include_router(audit_router)
router.include_router(site_intelligence_router)
router.include_router(engine_observation_router)
router.include_router(optimization_router)
router.include_router(reporting_router)

api_router = router
