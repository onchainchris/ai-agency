from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class RobotsTxtSnapshotRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    tracked_domain_id: uuid.UUID | None
    source_url: str
    final_url: str | None
    fetch_status: str
    status_code: int | None
    fetched_at: datetime | None
    etag: str | None
    last_modified: str | None
    body_artifact_uri: str | None
    parsed_summary_json: dict | None
    created_at: datetime
    updated_at: datetime


class SitemapArtifactRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    tracked_domain_id: uuid.UUID | None
    source_kind: str
    source_url: str
    final_url: str | None
    fetch_status: str
    status_code: int | None
    sitemap_type: str | None
    url_count: int
    nested_sitemap_count: int
    fetched_at: datetime | None
    body_artifact_uri: str | None
    parsed_summary_json: dict | None
    created_at: datetime
    updated_at: datetime


class DiscoveredUrlRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    tracked_domain_id: uuid.UUID | None
    source_type: str
    source_reference: str | None
    url: str
    normalized_url_hash: str
    depth: int
    priority_score: int
    discovery_reason: str | None
    is_allowed_by_robots: bool | None
    canonical_hint_url: str | None
    status: str
    created_at: datetime
    updated_at: datetime


class CrawlTargetRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    discovered_url_id: uuid.UUID | None
    tracked_domain_id: uuid.UUID | None
    target_type: str
    url: str
    normalized_url_hash: str
    depth: int
    priority_score: int
    fetch_strategy: str
    status: str
    scheduled_at: datetime | None
    claimed_at: datetime | None
    started_at: datetime | None
    finished_at: datetime | None
    last_http_status: int | None
    last_error_code: str | None
    last_error_message: str | None
    metadata_json: dict | None
    created_at: datetime
    updated_at: datetime


class PageFetchAttemptRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    crawl_target_id: uuid.UUID
    attempt_number: int
    requested_url: str
    final_url: str | None
    http_status: int | None
    network_error_code: str | None
    network_error_message: str | None
    started_at: datetime | None
    finished_at: datetime | None
    response_headers_json: dict | None
    diagnostics_json: dict | None
    created_at: datetime
    updated_at: datetime


class PageSnapshotRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    crawl_target_id: uuid.UUID
    tracked_domain_id: uuid.UUID | None
    url: str
    final_url: str | None
    normalized_url_hash: str
    fetch_strategy: str
    status_code: int | None
    content_type: str | None
    content_length_bytes: int | None
    response_timing_ms: int | None
    redirect_count: int
    canonical_url: str | None
    title: str | None
    meta_description: str | None
    is_html: bool
    html_artifact_uri: str | None
    extracted_text_artifact_uri: str | None
    extracted_metadata_json: dict | None
    fetched_at: datetime | None
    created_at: datetime
    updated_at: datetime


class RenderArtifactRead(ORMModel):
    id: uuid.UUID
    audit_run_id: uuid.UUID
    page_snapshot_id: uuid.UUID
    tracked_domain_id: uuid.UUID | None
    render_strategy: str
    renderer_name: str
    status: str
    rendered_html_artifact_uri: str | None
    screenshot_artifact_uri: str | None
    content_parity_status: str | None
    content_parity_json: dict | None
    render_timing_ms: int | None
    js_required_detected: bool
    used_fallback: bool
    error_code: str | None
    error_message: str | None
    rendered_metadata_json: dict | None
    rendered_at: datetime | None
    created_at: datetime
    updated_at: datetime
