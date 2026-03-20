"""optimization baseline

Revision ID: 0004_optimization_baseline
Revises: 0003_site_intelligence_baseline
Create Date: 2026-03-20 04:15:00
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0004_optimization_baseline"
down_revision = "0003_site_intelligence_baseline"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "page_feature_sets",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("page_snapshot_id", sa.Uuid(), nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("status_code_ok", sa.Boolean(), nullable=False),
        sa.Column("is_html", sa.Boolean(), nullable=False),
        sa.Column("title_present", sa.Boolean(), nullable=False),
        sa.Column("meta_description_present", sa.Boolean(), nullable=False),
        sa.Column("canonical_present", sa.Boolean(), nullable=False),
        sa.Column("h1_present", sa.Boolean(), nullable=False),
        sa.Column("heading_count", sa.Integer(), nullable=False),
        sa.Column("word_count", sa.Integer(), nullable=False),
        sa.Column("internal_link_count", sa.Integer(), nullable=False),
        sa.Column("freshness_signal", sa.Boolean(), nullable=False),
        sa.Column("feature_payload_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["page_snapshot_id"], ["page_snapshots.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("page_snapshot_id", name="uq_page_feature_sets_snapshot"),
    )
    op.create_index(
        "ix_page_feature_sets_run_snapshot",
        "page_feature_sets",
        ["audit_run_id", "page_snapshot_id"],
        unique=False,
    )

    op.create_table(
        "page_issues",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("page_snapshot_id", sa.Uuid(), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("code", sa.String(length=128), nullable=False),
        sa.Column("severity", sa.String(length=32), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("recommendation_hint", sa.Text(), nullable=True),
        sa.Column("evidence_json", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["page_snapshot_id"], ["page_snapshots.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "page_snapshot_id", "code", name="uq_page_issues_run_snapshot_code"),
    )
    op.create_index("ix_page_issues_run_severity", "page_issues", ["audit_run_id", "severity"], unique=False)
    op.create_index("ix_page_issues_run_code", "page_issues", ["audit_run_id", "code"], unique=False)

    op.create_table(
        "page_scores",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("page_snapshot_id", sa.Uuid(), nullable=False),
        sa.Column("scoring_model_version_id", sa.Uuid(), nullable=True),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("eligibility_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("extractability_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("overall_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("diagnostics_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["page_snapshot_id"], ["page_snapshots.id"]),
        sa.ForeignKeyConstraint(["scoring_model_version_id"], ["scoring_model_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "page_snapshot_id", name="uq_page_scores_run_snapshot"),
    )
    op.create_index("ix_page_scores_run_overall", "page_scores", ["audit_run_id", "overall_score"], unique=False)

    op.create_table(
        "audit_scorecards",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("scoring_model_version_id", sa.Uuid(), nullable=True),
        sa.Column("page_count", sa.Integer(), nullable=False),
        sa.Column("issue_count", sa.Integer(), nullable=False),
        sa.Column("average_eligibility_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("average_extractability_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("overall_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("score_payload_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["scoring_model_version_id"], ["scoring_model_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", name="uq_audit_scorecards_run"),
    )

    op.create_table(
        "domain_scores",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("tracked_domain_id", sa.Uuid(), nullable=True),
        sa.Column("scoring_model_version_id", sa.Uuid(), nullable=True),
        sa.Column("normalized_domain", sa.String(length=255), nullable=False),
        sa.Column("page_count", sa.Integer(), nullable=False),
        sa.Column("average_eligibility_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("average_extractability_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("overall_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("diagnostics_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["tracked_domain_id"], ["tracked_domains.id"]),
        sa.ForeignKeyConstraint(["scoring_model_version_id"], ["scoring_model_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "tracked_domain_id", name="uq_domain_scores_run_domain"),
    )
    op.create_index("ix_domain_scores_run_overall", "domain_scores", ["audit_run_id", "overall_score"], unique=False)

    op.create_table(
        "recommendations",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("recommendation_rule_version_id", sa.Uuid(), nullable=True),
        sa.Column("code", sa.String(length=128), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column("target_scope", sa.String(length=64), nullable=False),
        sa.Column("affected_page_count", sa.Integer(), nullable=False),
        sa.Column("effort", sa.String(length=32), nullable=False),
        sa.Column("confidence_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("recommendation_payload_json", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["recommendation_rule_version_id"], ["recommendation_rule_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "code", name="uq_recommendations_run_code"),
    )
    op.create_index(
        "ix_recommendations_run_priority",
        "recommendations",
        ["audit_run_id", "priority"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_recommendations_run_priority", table_name="recommendations")
    op.drop_table("recommendations")

    op.drop_index("ix_domain_scores_run_overall", table_name="domain_scores")
    op.drop_table("domain_scores")

    op.drop_table("audit_scorecards")

    op.drop_index("ix_page_scores_run_overall", table_name="page_scores")
    op.drop_table("page_scores")

    op.drop_index("ix_page_issues_run_code", table_name="page_issues")
    op.drop_index("ix_page_issues_run_severity", table_name="page_issues")
    op.drop_table("page_issues")

    op.drop_index("ix_page_feature_sets_run_snapshot", table_name="page_feature_sets")
    op.drop_table("page_feature_sets")
