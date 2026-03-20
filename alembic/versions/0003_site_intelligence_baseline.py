"""site intelligence baseline

Revision ID: 0003_site_intelligence_baseline
Revises: 0002_audit_orchestration
Create Date: 2026-03-20 03:40:00
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0003_site_intelligence_baseline"
down_revision = "0002_audit_orchestration"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "robots_txt_snapshots",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("tracked_domain_id", sa.Uuid(), nullable=True),
        sa.Column("source_url", sa.String(length=2048), nullable=False),
        sa.Column("final_url", sa.String(length=2048), nullable=True),
        sa.Column("fetch_status", sa.String(length=64), nullable=False),
        sa.Column("status_code", sa.Integer(), nullable=True),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("etag", sa.String(length=512), nullable=True),
        sa.Column("last_modified", sa.String(length=512), nullable=True),
        sa.Column("body_artifact_uri", sa.String(length=2048), nullable=True),
        sa.Column("parsed_summary_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["tracked_domain_id"], ["tracked_domains.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_robots_txt_snapshots_run_domain",
        "robots_txt_snapshots",
        ["audit_run_id", "tracked_domain_id"],
        unique=False,
    )

    op.create_table(
        "sitemap_artifacts",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("tracked_domain_id", sa.Uuid(), nullable=True),
        sa.Column("source_kind", sa.String(length=64), nullable=False),
        sa.Column("source_url", sa.String(length=2048), nullable=False),
        sa.Column("final_url", sa.String(length=2048), nullable=True),
        sa.Column("fetch_status", sa.String(length=64), nullable=False),
        sa.Column("status_code", sa.Integer(), nullable=True),
        sa.Column("sitemap_type", sa.String(length=64), nullable=True),
        sa.Column("url_count", sa.Integer(), nullable=False),
        sa.Column("nested_sitemap_count", sa.Integer(), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("body_artifact_uri", sa.String(length=2048), nullable=True),
        sa.Column("parsed_summary_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["tracked_domain_id"], ["tracked_domains.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_sitemap_artifacts_run_domain",
        "sitemap_artifacts",
        ["audit_run_id", "tracked_domain_id"],
        unique=False,
    )

    op.create_table(
        "discovered_urls",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("tracked_domain_id", sa.Uuid(), nullable=True),
        sa.Column("source_type", sa.String(length=64), nullable=False),
        sa.Column("source_reference", sa.String(length=2048), nullable=True),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("normalized_url_hash", sa.String(length=64), nullable=False),
        sa.Column("depth", sa.Integer(), nullable=False),
        sa.Column("priority_score", sa.Integer(), nullable=False),
        sa.Column("discovery_reason", sa.String(length=128), nullable=True),
        sa.Column("is_allowed_by_robots", sa.Boolean(), nullable=True),
        sa.Column("canonical_hint_url", sa.String(length=2048), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["tracked_domain_id"], ["tracked_domains.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "normalized_url_hash", name="uq_discovered_urls_run_hash"),
    )
    op.create_index("ix_discovered_urls_run_status", "discovered_urls", ["audit_run_id", "status"], unique=False)
    op.create_index("ix_discovered_urls_run_depth", "discovered_urls", ["audit_run_id", "depth"], unique=False)

    op.create_table(
        "crawl_targets",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("discovered_url_id", sa.Uuid(), nullable=True),
        sa.Column("tracked_domain_id", sa.Uuid(), nullable=True),
        sa.Column("target_type", sa.String(length=64), nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("normalized_url_hash", sa.String(length=64), nullable=False),
        sa.Column("depth", sa.Integer(), nullable=False),
        sa.Column("priority_score", sa.Integer(), nullable=False),
        sa.Column("fetch_strategy", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("claimed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_http_status", sa.Integer(), nullable=True),
        sa.Column("last_error_code", sa.String(length=128), nullable=True),
        sa.Column("last_error_message", sa.Text(), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["discovered_url_id"], ["discovered_urls.id"]),
        sa.ForeignKeyConstraint(["tracked_domain_id"], ["tracked_domains.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "audit_run_id",
            "target_type",
            "normalized_url_hash",
            name="uq_crawl_targets_run_type_hash",
        ),
    )
    op.create_index("ix_crawl_targets_run_status", "crawl_targets", ["audit_run_id", "status"], unique=False)
    op.create_index(
        "ix_crawl_targets_run_priority",
        "crawl_targets",
        ["audit_run_id", "priority_score"],
        unique=False,
    )
    op.create_index(
        "ix_crawl_targets_type_status",
        "crawl_targets",
        ["target_type", "status"],
        unique=False,
    )

    op.create_table(
        "page_fetch_attempts",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("crawl_target_id", sa.Uuid(), nullable=False),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column("requested_url", sa.String(length=2048), nullable=False),
        sa.Column("final_url", sa.String(length=2048), nullable=True),
        sa.Column("http_status", sa.Integer(), nullable=True),
        sa.Column("network_error_code", sa.String(length=128), nullable=True),
        sa.Column("network_error_message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("response_headers_json", sa.JSON(), nullable=True),
        sa.Column("diagnostics_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["crawl_target_id"], ["crawl_targets.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("crawl_target_id", "attempt_number", name="uq_page_fetch_attempts_target_attempt"),
    )
    op.create_index(
        "ix_page_fetch_attempts_run_target",
        "page_fetch_attempts",
        ["audit_run_id", "crawl_target_id"],
        unique=False,
    )

    op.create_table(
        "page_snapshots",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("crawl_target_id", sa.Uuid(), nullable=False),
        sa.Column("tracked_domain_id", sa.Uuid(), nullable=True),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("final_url", sa.String(length=2048), nullable=True),
        sa.Column("normalized_url_hash", sa.String(length=64), nullable=False),
        sa.Column("fetch_strategy", sa.String(length=64), nullable=False),
        sa.Column("status_code", sa.Integer(), nullable=True),
        sa.Column("content_type", sa.String(length=255), nullable=True),
        sa.Column("content_length_bytes", sa.BigInteger(), nullable=True),
        sa.Column("response_timing_ms", sa.Integer(), nullable=True),
        sa.Column("redirect_count", sa.Integer(), nullable=False),
        sa.Column("canonical_url", sa.String(length=2048), nullable=True),
        sa.Column("title", sa.String(length=1024), nullable=True),
        sa.Column("meta_description", sa.Text(), nullable=True),
        sa.Column("is_html", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("html_artifact_uri", sa.String(length=2048), nullable=True),
        sa.Column("extracted_text_artifact_uri", sa.String(length=2048), nullable=True),
        sa.Column("extracted_metadata_json", sa.JSON(), nullable=True),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["crawl_target_id"], ["crawl_targets.id"]),
        sa.ForeignKeyConstraint(["tracked_domain_id"], ["tracked_domains.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_page_snapshots_run_domain",
        "page_snapshots",
        ["audit_run_id", "tracked_domain_id"],
        unique=False,
    )
    op.create_index(
        "ix_page_snapshots_run_hash",
        "page_snapshots",
        ["audit_run_id", "normalized_url_hash"],
        unique=False,
    )
    op.create_index("ix_page_snapshots_target", "page_snapshots", ["crawl_target_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_page_snapshots_target", table_name="page_snapshots")
    op.drop_index("ix_page_snapshots_run_hash", table_name="page_snapshots")
    op.drop_index("ix_page_snapshots_run_domain", table_name="page_snapshots")
    op.drop_table("page_snapshots")

    op.drop_index("ix_page_fetch_attempts_run_target", table_name="page_fetch_attempts")
    op.drop_table("page_fetch_attempts")

    op.drop_index("ix_crawl_targets_type_status", table_name="crawl_targets")
    op.drop_index("ix_crawl_targets_run_priority", table_name="crawl_targets")
    op.drop_index("ix_crawl_targets_run_status", table_name="crawl_targets")
    op.drop_table("crawl_targets")

    op.drop_index("ix_discovered_urls_run_depth", table_name="discovered_urls")
    op.drop_index("ix_discovered_urls_run_status", table_name="discovered_urls")
    op.drop_table("discovered_urls")

    op.drop_index("ix_sitemap_artifacts_run_domain", table_name="sitemap_artifacts")
    op.drop_table("sitemap_artifacts")

    op.drop_index("ix_robots_txt_snapshots_run_domain", table_name="robots_txt_snapshots")
    op.drop_table("robots_txt_snapshots")
