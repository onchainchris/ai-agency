"""audit orchestration baseline

Revision ID: 0002_audit_orchestration
Revises: 0001_project_control_baseline
Create Date: 2026-03-20 01:55:00
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0002_audit_orchestration"
down_revision = "0001_project_control_baseline"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "scoring_model_versions",
        sa.Column("version_key", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("weights_json", sa.JSON(), nullable=True),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("version_key"),
    )

    op.create_table(
        "recommendation_rule_versions",
        sa.Column("version_key", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("ruleset_artifact_uri", sa.String(length=512), nullable=True),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("version_key"),
    )

    op.create_table(
        "validation_policy_versions",
        sa.Column("version_key", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("policy_json", sa.JSON(), nullable=True),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("version_key"),
    )

    op.create_table(
        "audit_runs",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("audit_profile_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("trigger_type", sa.String(length=64), nullable=False),
        sa.Column("triggered_by_user_id", sa.Uuid(), nullable=True),
        sa.Column("scoring_model_version_id", sa.Uuid(), nullable=True),
        sa.Column("recommendation_rule_version_id", sa.Uuid(), nullable=True),
        sa.Column("validation_policy_version_id", sa.Uuid(), nullable=True),
        sa.Column("frozen_config_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["audit_profile_id"], ["audit_profiles.id"]),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.ForeignKeyConstraint(["recommendation_rule_version_id"], ["recommendation_rule_versions.id"]),
        sa.ForeignKeyConstraint(["scoring_model_version_id"], ["scoring_model_versions.id"]),
        sa.ForeignKeyConstraint(["triggered_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["validation_policy_version_id"], ["validation_policy_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_audit_runs_project_created_at", "audit_runs", ["project_id", "created_at"], unique=False)
    op.create_index("ix_audit_runs_status_created_at", "audit_runs", ["status", "created_at"], unique=False)
    op.create_index("ix_audit_runs_project_status", "audit_runs", ["project_id", "status"], unique=False)

    op.create_table(
        "audit_run_engines",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("engine_id", sa.Uuid(), nullable=False),
        sa.Column("engine_config_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["engine_config_id"], ["engine_configs.id"]),
        sa.ForeignKeyConstraint(["engine_id"], ["engines.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "engine_id", name="uq_audit_run_engines_run_engine"),
    )

    op.create_table(
        "audit_run_locales",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("locale_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["locale_id"], ["locales.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "locale_id", name="uq_audit_run_locales_run_locale"),
    )

    op.create_table(
        "audit_run_status_events",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("from_status", sa.String(length=64), nullable=True),
        sa.Column("to_status", sa.String(length=64), nullable=False),
        sa.Column("reason_code", sa.String(length=128), nullable=True),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_audit_run_status_events_run_created_at",
        "audit_run_status_events",
        ["audit_run_id", "created_at"],
        unique=False,
    )

    op.create_table(
        "audit_stage_checkpoints",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("stage", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expected_job_count", sa.Integer(), nullable=False),
        sa.Column("completed_job_count", sa.Integer(), nullable=False),
        sa.Column("failed_job_count", sa.Integer(), nullable=False),
        sa.Column("warning_count", sa.Integer(), nullable=False),
        sa.Column("checkpoint_payload_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("audit_run_id", "stage", name="uq_audit_stage_checkpoints_run_stage"),
    )
    op.create_index(
        "ix_audit_stage_checkpoints_run_stage",
        "audit_stage_checkpoints",
        ["audit_run_id", "stage"],
        unique=False,
    )

    op.create_table(
        "job_executions",
        sa.Column("audit_run_id", sa.Uuid(), nullable=True),
        sa.Column("queue_name", sa.String(length=128), nullable=False),
        sa.Column("job_type", sa.String(length=128), nullable=False),
        sa.Column("target_entity_type", sa.String(length=128), nullable=True),
        sa.Column("target_entity_id", sa.Uuid(), nullable=True),
        sa.Column("idempotency_key", sa.String(length=255), nullable=False),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("worker_id", sa.String(length=255), nullable=True),
        sa.Column("error_code", sa.String(length=128), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("diagnostics_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "queue_name",
            "idempotency_key",
            "attempt_number",
            name="uq_job_executions_idempotency_attempt",
        ),
    )
    op.create_index(
        "ix_job_executions_run_queue_status",
        "job_executions",
        ["audit_run_id", "queue_name", "status"],
        unique=False,
    )
    op.create_index(
        "ix_job_executions_status_started_at",
        "job_executions",
        ["status", "started_at"],
        unique=False,
    )
    op.create_index(
        "ix_job_executions_target",
        "job_executions",
        ["target_entity_type", "target_entity_id"],
        unique=False,
    )

    op.create_table(
        "run_warnings",
        sa.Column("audit_run_id", sa.Uuid(), nullable=False),
        sa.Column("stage", sa.String(length=128), nullable=False),
        sa.Column("severity", sa.String(length=64), nullable=False),
        sa.Column("code", sa.String(length=128), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("entity_type", sa.String(length=128), nullable=True),
        sa.Column("entity_id", sa.Uuid(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["audit_run_id"], ["audit_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_run_warnings_run_stage", "run_warnings", ["audit_run_id", "stage"], unique=False)
    op.create_index("ix_run_warnings_run_severity", "run_warnings", ["audit_run_id", "severity"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_run_warnings_run_severity", table_name="run_warnings")
    op.drop_index("ix_run_warnings_run_stage", table_name="run_warnings")
    op.drop_table("run_warnings")

    op.drop_index("ix_job_executions_target", table_name="job_executions")
    op.drop_index("ix_job_executions_status_started_at", table_name="job_executions")
    op.drop_index("ix_job_executions_run_queue_status", table_name="job_executions")
    op.drop_table("job_executions")

    op.drop_index("ix_audit_stage_checkpoints_run_stage", table_name="audit_stage_checkpoints")
    op.drop_table("audit_stage_checkpoints")

    op.drop_index("ix_audit_run_status_events_run_created_at", table_name="audit_run_status_events")
    op.drop_table("audit_run_status_events")

    op.drop_table("audit_run_locales")
    op.drop_table("audit_run_engines")

    op.drop_index("ix_audit_runs_project_status", table_name="audit_runs")
    op.drop_index("ix_audit_runs_status_created_at", table_name="audit_runs")
    op.drop_index("ix_audit_runs_project_created_at", table_name="audit_runs")
    op.drop_table("audit_runs")

    op.drop_table("validation_policy_versions")
    op.drop_table("recommendation_rule_versions")
    op.drop_table("scoring_model_versions")
