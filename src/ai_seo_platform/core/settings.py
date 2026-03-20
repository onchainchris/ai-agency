from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="ai-seo-platform", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_prefix: str = Field(default="/v1", alias="API_PREFIX")
    worker_dispatch_mode: str = Field(default="database_only", alias="WORKER_DISPATCH_MODE")
    artifact_local_dir: str = Field(default=".artifacts", alias="ARTIFACT_LOCAL_DIR")

    database_url: str = Field(alias="DATABASE_URL")
    redis_url: str = Field(alias="REDIS_URL")
    celery_broker_url: str = Field(alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(alias="CELERY_RESULT_BACKEND")

    s3_endpoint_url: str | None = Field(default=None, alias="S3_ENDPOINT_URL")
    s3_access_key: str | None = Field(default=None, alias="S3_ACCESS_KEY")
    s3_secret_key: str | None = Field(default=None, alias="S3_SECRET_KEY")
    s3_bucket: str = Field(default="ai-seo-platform-local", alias="S3_BUCKET")
    s3_region: str = Field(default="us-east-1", alias="S3_REGION")

    crawl_user_agent: str = Field(default="AISEOPlatformBot/0.1", alias="CRAWL_USER_AGENT")
    crawl_request_timeout_seconds: float = Field(
        default=20.0, alias="CRAWL_REQUEST_TIMEOUT_SECONDS"
    )

    auth_mode: str = Field(default="dev-bypass", alias="AUTH_MODE")
    auth_dev_user_email: str = Field(default="admin@example.com", alias="AUTH_DEV_USER_EMAIL")

    sentry_dsn: str | None = Field(default=None, alias="SENTRY_DSN")
    otel_exporter_otlp_endpoint: str | None = Field(
        default=None, alias="OTEL_EXPORTER_OTLP_ENDPOINT"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
