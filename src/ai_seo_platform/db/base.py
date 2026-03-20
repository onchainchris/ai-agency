from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import models so Alembic metadata includes them.
from ai_seo_platform.domains.audit_engine import models as audit_engine_models  # noqa: E402,F401
from ai_seo_platform.domains.engine_observation import models as engine_observation_models  # noqa: E402,F401
from ai_seo_platform.domains.optimization_engine import models as optimization_engine_models  # noqa: E402,F401
from ai_seo_platform.domains.project_control import models as project_control_models  # noqa: E402,F401
from ai_seo_platform.domains.reporting import models as reporting_models  # noqa: E402,F401
from ai_seo_platform.domains.site_intelligence import models as site_intelligence_models  # noqa: E402,F401
