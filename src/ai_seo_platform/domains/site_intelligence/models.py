from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from ai_seo_platform.db.base import Base
from ai_seo_platform.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class RobotsTxtSnapshot(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "robots_txt_snapshots"
    __table_args__ = (
        Index("ix_robots_txt_snapshots_run_domain", "audit_run_id", "tracked_domain_id"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    tracked_domain_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tracked_domains.id"), nullable=True
    )
    source_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    final_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    fetch_status: Mapped[str] = mapped_column(String(64), nullable=False, default="fetched")
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    etag: Mapped[str | None] = mapped_column(String(512), nullable=True)
    last_modified: Mapped[str | None] = mapped_column(String(512), nullable=True)
    body_artifact_uri: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    parsed_summary_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class SitemapArtifact(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "sitemap_artifacts"
    __table_args__ = (
        Index("ix_sitemap_artifacts_run_domain", "audit_run_id", "tracked_domain_id"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    tracked_domain_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tracked_domains.id"), nullable=True
    )
    source_kind: Mapped[str] = mapped_column(String(64), nullable=False, default="default")
    source_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    final_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    fetch_status: Mapped[str] = mapped_column(String(64), nullable=False, default="fetched")
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sitemap_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    url_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    nested_sitemap_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    body_artifact_uri: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    parsed_summary_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DiscoveredUrl(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "discovered_urls"
    __table_args__ = (
        UniqueConstraint("audit_run_id", "normalized_url_hash", name="uq_discovered_urls_run_hash"),
        Index("ix_discovered_urls_run_status", "audit_run_id", "status"),
        Index("ix_discovered_urls_run_depth", "audit_run_id", "depth"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    tracked_domain_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tracked_domains.id"), nullable=True
    )
    source_type: Mapped[str] = mapped_column(String(64), nullable=False)
    source_reference: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    normalized_url_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    depth: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    priority_score: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    discovery_reason: Mapped[str | None] = mapped_column(String(128), nullable=True)
    is_allowed_by_robots: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    canonical_hint_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="candidate")


class CrawlTarget(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "crawl_targets"
    __table_args__ = (
        UniqueConstraint(
            "audit_run_id",
            "target_type",
            "normalized_url_hash",
            name="uq_crawl_targets_run_type_hash",
        ),
        Index("ix_crawl_targets_run_status", "audit_run_id", "status"),
        Index("ix_crawl_targets_run_priority", "audit_run_id", "priority_score"),
        Index("ix_crawl_targets_type_status", "target_type", "status"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    discovered_url_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("discovered_urls.id"), nullable=True
    )
    tracked_domain_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tracked_domains.id"), nullable=True
    )
    target_type: Mapped[str] = mapped_column(String(64), nullable=False)
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    normalized_url_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    depth: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    priority_score: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    fetch_strategy: Mapped[str] = mapped_column(String(64), nullable=False, default="raw")
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="queued")
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    claimed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_http_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    last_error_code: Mapped[str | None] = mapped_column(String(128), nullable=True)
    last_error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class PageFetchAttempt(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "page_fetch_attempts"
    __table_args__ = (
        UniqueConstraint(
            "crawl_target_id", "attempt_number", name="uq_page_fetch_attempts_target_attempt"
        ),
        Index("ix_page_fetch_attempts_run_target", "audit_run_id", "crawl_target_id"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    crawl_target_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("crawl_targets.id"), nullable=False)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    requested_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    final_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    http_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    network_error_code: Mapped[str | None] = mapped_column(String(128), nullable=True)
    network_error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    response_headers_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    diagnostics_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class PageSnapshot(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "page_snapshots"
    __table_args__ = (
        Index("ix_page_snapshots_run_domain", "audit_run_id", "tracked_domain_id"),
        Index("ix_page_snapshots_run_hash", "audit_run_id", "normalized_url_hash"),
        Index("ix_page_snapshots_target", "crawl_target_id"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    crawl_target_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("crawl_targets.id"), nullable=False)
    tracked_domain_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tracked_domains.id"), nullable=True
    )
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    final_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    normalized_url_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    fetch_strategy: Mapped[str] = mapped_column(String(64), nullable=False, default="raw")
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    content_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    content_length_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    response_timing_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    redirect_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    canonical_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    title: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    meta_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_html: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    html_artifact_uri: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    extracted_text_artifact_uri: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    extracted_metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class RenderArtifact(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "render_artifacts"
    __table_args__ = (
        UniqueConstraint("page_snapshot_id", name="uq_render_artifacts_snapshot"),
        Index("ix_render_artifacts_run_status", "audit_run_id", "status"),
    )

    audit_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    page_snapshot_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("page_snapshots.id"), nullable=False)
    tracked_domain_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tracked_domains.id"), nullable=True
    )
    render_strategy: Mapped[str] = mapped_column(String(64), nullable=False, default="raw-fallback")
    renderer_name: Mapped[str] = mapped_column(String(128), nullable=False, default="raw-fallback")
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="completed")
    rendered_html_artifact_uri: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    screenshot_artifact_uri: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    content_parity_status: Mapped[str | None] = mapped_column(String(64), nullable=True)
    content_parity_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    render_timing_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    js_required_detected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    used_fallback: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    error_code: Mapped[str | None] = mapped_column(String(128), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    rendered_metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    rendered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
