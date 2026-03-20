"""reporting baseline

Revision ID: 0005_reporting_baseline
Revises: 0004_optimization_baseline
Create Date: 2026-03-20 04:35:00
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0005_reporting_baseline"
down_revision = "0004_optimization_baseline"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "audit_report_artifacts",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("report_type", sa.String(length=64), nullable=False),
        sa.Column("format", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("artifact_uri", sa.String(length=2048), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("summary_text", sa.Text(), nullable=True),
        sa.Column("report_payload_json", sa.JSON(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "audit_run_id",
            "report_type",
            "format",
            name="uq_audit_report_artifacts_run_type_format",
        ),
    )
    op.create_index(
        "ix_audit_report_artifacts_run_generated",
        "audit_report_artifacts",
        ["audit_run_id", "generated_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_audit_report_artifacts_run_generated", table_name="audit_report_artifacts")
    op.drop_table("audit_report_artifacts")
