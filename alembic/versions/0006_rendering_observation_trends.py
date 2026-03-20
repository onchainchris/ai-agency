"""rendering, observation, and trend baselines

Revision ID: 0006_rendering_observation_trends
Revises: 0005_reporting_baseline
Create Date: 2026-03-20 05:10:00
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0006_rendering_observation_trends"
down_revision = "0005_reporting_baseline"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "render_artifacts",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("page_snapshot_id", sa.Uuid(), nullable=False),
        sa.Column("tracked_domain_id", sa.Uuid(), nullable=True),
        sa.Column("render_strategy", sa.String(length=64), nullable=False),
        sa.Column("renderer_name", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("rendered_html_artifact_uri", sa.String(length=2048), nullable=True),
        sa.Column("screenshot_artifact_uri", sa.String(length=2048), nullable=True),
        sa.Column("content_parity_status", sa.String(length=64), nullable=True),
        sa.Column("content_parity_json", sa.JSON(), nullable=True),
        sa.Column("render_timing_ms", sa.Integer(), nullable=True),
        sa.Column("js_required_detected", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("used_fallback", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("error_code", sa.String(length=128), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("rendered_metadata_json", sa.JSON(), nullable=True),
        sa.Column("rendered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["page_snapshot_id"], ["page_snapshots.id"]),
        sa.ForeignKeyConstraint(["tracked_domain_id"], ["tracked_domains.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("page_snapshot_id", name="uq_render_artifacts_snapshot"),
    )
    op.create_index("ix_render_artifacts_run_status", "render_artifacts", ["audit_run_id", "status"], unique=False)

    op.create_table(
        "prompt_runs",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("prompt_id", sa.Uuid(), nullable=False),
        sa.Column("engine_id", sa.Uuid(), nullable=False),
        sa.Column("locale_id", sa.Uuid(), nullable=True),
        sa.Column("run_index", sa.Integer(), nullable=False),
        sa.Column("adapter_key", sa.String(length=128), nullable=False),
        sa.Column("execution_mode", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("prompt_text", sa.Text(), nullable=False),
        sa.Column("grounded", sa.Boolean(), nullable=False),
        sa.Column("mention_target_domain", sa.Boolean(), nullable=False),
        sa.Column("citation_target_domain", sa.Boolean(), nullable=False),
        sa.Column("response_artifact_uri", sa.String(length=2048), nullable=True),
        sa.Column("response_text", sa.Text(), nullable=True),
        sa.Column("response_summary_json", sa.JSON(), nullable=True),
        sa.Column("top_cited_domain", sa.String(length=255), nullable=True),
        sa.Column("top_cited_url", sa.String(length=2048), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_code", sa.String(length=128), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["prompt_id"], ["prompts.id"]),
        sa.ForeignKeyConstraint(["engine_id"], ["engines.id"]),
        sa.ForeignKeyConstraint(["locale_id"], ["locales.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "prompt_id", "engine_id", "locale_id", "run_index", name="uq_prompt_runs_scope_run"),
    )
    op.create_index("ix_prompt_runs_audit_engine", "prompt_runs", ["audit_run_id", "engine_id"], unique=False)
    op.create_index("ix_prompt_runs_status", "prompt_runs", ["status", "created_at"], unique=False)

    op.create_table(
        "prompt_citations",
        sa.Column("prompt_run_id", sa.Uuid(), nullable=False),
        sa.Column("domain", sa.String(length=255), nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=True),
        sa.Column("title", sa.String(length=1024), nullable=True),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("source_type", sa.String(length=64), nullable=False),
        sa.Column("is_target_domain", sa.Boolean(), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["prompt_run_id"], ["prompt_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("prompt_run_id", "position", name="uq_prompt_citations_run_position"),
    )
    op.create_index("ix_prompt_citations_run_target", "prompt_citations", ["prompt_run_id", "is_target_domain"], unique=False)

    op.create_table(
        "prompt_mentions",
        sa.Column("prompt_run_id", sa.Uuid(), nullable=False),
        sa.Column("domain", sa.String(length=255), nullable=False),
        sa.Column("mention_type", sa.String(length=64), nullable=False),
        sa.Column("is_target_domain", sa.Boolean(), nullable=False),
        sa.Column("context_text", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["prompt_run_id"], ["prompt_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_prompt_mentions_run_domain", "prompt_mentions", ["prompt_run_id", "domain"], unique=False)

    op.create_table(
        "prompt_visibility_scores",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("prompt_id", sa.Uuid(), nullable=False),
        sa.Column("engine_id", sa.Uuid(), nullable=False),
        sa.Column("locale_id", sa.Uuid(), nullable=True),
        sa.Column("run_count", sa.Integer(), nullable=False),
        sa.Column("mention_rate", sa.Numeric(5, 2), nullable=False),
        sa.Column("citation_rate", sa.Numeric(5, 2), nullable=False),
        sa.Column("average_citation_position", sa.Numeric(5, 2), nullable=True),
        sa.Column("visibility_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("top_cited_domain", sa.String(length=255), nullable=True),
        sa.Column("top_cited_url", sa.String(length=2048), nullable=True),
        sa.Column("diagnostics_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["prompt_id"], ["prompts.id"]),
        sa.ForeignKeyConstraint(["engine_id"], ["engines.id"]),
        sa.ForeignKeyConstraint(["locale_id"], ["locales.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "prompt_id", "engine_id", name="uq_prompt_visibility_scores_scope"),
    )
    op.create_index("ix_prompt_visibility_scores_audit_engine", "prompt_visibility_scores", ["audit_run_id", "engine_id"], unique=False)

    op.create_table(
        "engine_visibility_scores",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("engine_id", sa.Uuid(), nullable=False),
        sa.Column("prompt_count", sa.Integer(), nullable=False),
        sa.Column("mention_rate", sa.Numeric(5, 2), nullable=False),
        sa.Column("citation_rate", sa.Numeric(5, 2), nullable=False),
        sa.Column("visibility_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("share_of_voice_json", sa.JSON(), nullable=True),
        sa.Column("diagnostics_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["engine_id"], ["engines.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "engine_id", name="uq_engine_visibility_scores_scope"),
    )
    op.create_index("ix_engine_visibility_scores_audit_score", "engine_visibility_scores", ["audit_run_id", "visibility_score"], unique=False)

    op.create_table(
        "validation_plans",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("recommendation_id", sa.Uuid(), nullable=False),
        sa.Column("metric_name", sa.String(length=128), nullable=False),
        sa.Column("baseline_value", sa.String(length=255), nullable=True),
        sa.Column("target_value", sa.String(length=255), nullable=True),
        sa.Column("check_after_days", sa.Integer(), nullable=False),
        sa.Column("measure_scope", sa.String(length=64), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("validation_payload_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["recommendation_id"], ["recommendations.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "recommendation_id", name="uq_validation_plans_run_recommendation"),
    )
    op.create_index("ix_validation_plans_run_status", "validation_plans", ["audit_run_id", "status"], unique=False)

    op.create_table(
        "project_trend_snapshots",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("overall_score", sa.String(length=32), nullable=True),
        sa.Column("visibility_score", sa.String(length=32), nullable=True),
        sa.Column("issue_count", sa.Integer(), nullable=False),
        sa.Column("recommendation_count", sa.Integer(), nullable=False),
        sa.Column("page_count", sa.Integer(), nullable=False),
        sa.Column("snapshot_payload_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "audit_run_id", name="uq_project_trend_snapshots_project_audit"),
    )
    op.create_index("ix_project_trend_snapshots_project_created", "project_trend_snapshots", ["project_id", "created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_project_trend_snapshots_project_created", table_name="project_trend_snapshots")
    op.drop_table("project_trend_snapshots")

    op.drop_index("ix_validation_plans_run_status", table_name="validation_plans")
    op.drop_table("validation_plans")

    op.drop_index("ix_engine_visibility_scores_audit_score", table_name="engine_visibility_scores")
    op.drop_table("engine_visibility_scores")

    op.drop_index("ix_prompt_visibility_scores_audit_engine", table_name="prompt_visibility_scores")
    op.drop_table("prompt_visibility_scores")

    op.drop_index("ix_prompt_mentions_run_domain", table_name="prompt_mentions")
    op.drop_table("prompt_mentions")

    op.drop_index("ix_prompt_citations_run_target", table_name="prompt_citations")
    op.drop_table("prompt_citations")

    op.drop_index("ix_prompt_runs_status", table_name="prompt_runs")
    op.drop_index("ix_prompt_runs_audit_engine", table_name="prompt_runs")
    op.drop_table("prompt_runs")

    op.drop_index("ix_render_artifacts_run_status", table_name="render_artifacts")
    op.drop_table("render_artifacts")
