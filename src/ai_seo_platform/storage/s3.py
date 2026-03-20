import json
from pathlib import Path
from dataclasses import dataclass

from ai_seo_platform.core.settings import get_settings


@dataclass(frozen=True)
class ObjectStorageConfig:
    endpoint_url: str | None
    access_key: str | None
    secret_key: str | None
    bucket: str
    region: str


def get_object_storage_config() -> ObjectStorageConfig:
    settings = get_settings()
    return ObjectStorageConfig(
        endpoint_url=settings.s3_endpoint_url,
        access_key=settings.s3_access_key,
        secret_key=settings.s3_secret_key,
        bucket=settings.s3_bucket,
        region=settings.s3_region,
    )


def build_artifact_key(audit_run_id: str, category: str, filename: str) -> str:
    safe_category = category.strip().replace(" ", "-")
    safe_filename = filename.strip().lstrip("/")
    return f"audits/{audit_run_id}/{safe_category}/{safe_filename}"


def build_artifact_uri(audit_run_id: str, category: str, filename: str) -> str:
    config = get_object_storage_config()
    return f"s3://{config.bucket}/{build_artifact_key(audit_run_id, category, filename)}"


def build_robots_artifact_uri(audit_run_id: str, normalized_hash: str) -> str:
    return build_artifact_uri(audit_run_id, "robots", f"{normalized_hash}.txt")


def build_sitemap_artifact_uri(audit_run_id: str, normalized_hash: str) -> str:
    return build_artifact_uri(audit_run_id, "sitemaps", f"{normalized_hash}.xml")


def build_html_artifact_uri(audit_run_id: str, normalized_hash: str) -> str:
    return build_artifact_uri(audit_run_id, "html", f"{normalized_hash}.html")


def build_text_artifact_uri(audit_run_id: str, normalized_hash: str) -> str:
    return build_artifact_uri(audit_run_id, "text", f"{normalized_hash}.txt")


def get_local_artifact_root() -> Path:
    settings = get_settings()
    return Path(settings.artifact_local_dir).resolve()


def write_text_artifact(audit_run_id: str, category: str, filename: str, content: str) -> str:
    root = get_local_artifact_root()
    path = root / build_artifact_key(audit_run_id, category, filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return str(path)


def write_json_artifact(audit_run_id: str, category: str, filename: str, payload: dict) -> str:
    root = get_local_artifact_root()
    path = root / build_artifact_key(audit_run_id, category, filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return str(path)
