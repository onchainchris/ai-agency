from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ai_seo_platform.core.settings import get_settings

settings = get_settings()

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

