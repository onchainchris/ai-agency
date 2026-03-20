"""project control baseline

Revision ID: 0001_project_control_baseline
Revises:
Create Date: 2026-03-20 01:10:00
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0001_project_control_baseline"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "locales",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("country_code", sa.String(length=8), nullable=False),
        sa.Column("language_code", sa.String(length=8), nullable=False),
        sa.Column("timezone", sa.String(length=64), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "users",
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )

    op.create_table(
        "engines",
        sa.Column("key", sa.String(length=128), nullable=False),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("supports_citations", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("supports_locale", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("supports_repeat_runs", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("key"),
    )

    op.create_table(
        "workspaces",
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("default_locale_id", sa.Uuid(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["default_locale_id"], ["locales.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )

    op.create_table(
        "workspace_memberships",
        sa.Column("workspace_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("role", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("joined_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("workspace_id", "user_id", name="uq_workspace_memberships_workspace_user"),
    )
    op.create_index(
        "ix_workspace_memberships_workspace_role",
        "workspace_memberships",
        ["workspace_id", "role"],
        unique=False,
    )
    op.create_index("ix_workspace_memberships_user_id", "workspace_memberships", ["user_id"], unique=False)

    op.create_table(
        "projects",
        sa.Column("workspace_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("primary_domain_id", sa.Uuid(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("workspace_id", "slug", name="uq_projects_workspace_slug"),
    )
    op.create_index("ix_projects_workspace_status", "projects", ["workspace_id", "status"], unique=False)

    op.create_table(
        "tracked_domains",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("host", sa.String(length=255), nullable=False),
        sa.Column("scheme", sa.String(length=16), nullable=False),
        sa.Column("is_primary", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("normalized_domain", sa.String(length=255), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "normalized_domain", name="uq_tracked_domains_project_domain"),
    )
    op.create_index("ix_tracked_domains_project_id", "tracked_domains", ["project_id"], unique=False)

    op.create_foreign_key(
        "fk_projects_primary_domain_id_tracked_domains",
        "projects",
        "tracked_domains",
        ["primary_domain_id"],
        ["id"],
    )

    op.create_table(
        "competitor_domains",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("normalized_domain", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "normalized_domain", name="uq_competitor_domains_project_domain"),
    )
    op.create_index(
        "ix_competitor_domains_project_priority",
        "competitor_domains",
        ["project_id", "priority"],
        unique=False,
    )

    op.create_table(
        "engine_configs",
        sa.Column("workspace_id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=True),
        sa.Column("engine_id", sa.Uuid(), nullable=False),
        sa.Column("credential_ref", sa.String(length=255), nullable=True),
        sa.Column("rate_limit_profile", sa.String(length=128), nullable=True),
        sa.Column("execution_policy_json", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["engine_id"], ["engines.id"]),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("workspace_id", "project_id", "engine_id", name="uq_engine_configs_scope_engine"),
    )
    op.create_index(
        "ix_engine_configs_workspace_engine", "engine_configs", ["workspace_id", "engine_id"], unique=False
    )
    op.create_index(
        "ix_engine_configs_project_engine", "engine_configs", ["project_id", "engine_id"], unique=False
    )

    op.create_table(
        "audit_profiles",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("crawl_depth", sa.Integer(), nullable=False),
        sa.Column("max_pages", sa.Integer(), nullable=False),
        sa.Column("render_policy", sa.String(length=64), nullable=False),
        sa.Column("repeat_run_policy", sa.String(length=64), nullable=True),
        sa.Column("enabled_engine_set_json", sa.JSON(), nullable=True),
        sa.Column("config_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "name", name="uq_audit_profiles_project_name"),
    )
    op.create_index("ix_audit_profiles_project_status", "audit_profiles", ["project_id", "status"], unique=False)

    op.create_table(
        "prompt_libraries",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "name", name="uq_prompt_libraries_project_name"),
    )

    op.create_table(
        "prompt_clusters",
        sa.Column("prompt_library_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("cluster_type", sa.String(length=64), nullable=False),
        sa.Column("business_importance", sa.Numeric(5, 2), nullable=False),
        sa.Column("locale_scope_json", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["prompt_library_id"], ["prompt_libraries.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("prompt_library_id", "name", name="uq_prompt_clusters_library_name"),
    )
    op.create_index(
        "ix_prompt_clusters_library_type", "prompt_clusters", ["prompt_library_id", "cluster_type"], unique=False
    )

    op.create_table(
        "prompts",
        sa.Column("prompt_library_id", sa.Uuid(), nullable=False),
        sa.Column("prompt_cluster_id", sa.Uuid(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("normalized_text_hash", sa.String(length=128), nullable=False),
        sa.Column("intent_type", sa.String(length=64), nullable=False),
        sa.Column("importance_weight", sa.Numeric(5, 2), nullable=False),
        sa.Column("locale_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["locale_id"], ["locales.id"]),
        sa.ForeignKeyConstraint(["prompt_cluster_id"], ["prompt_clusters.id"]),
        sa.ForeignKeyConstraint(["prompt_library_id"], ["prompt_libraries.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "prompt_library_id",
            "normalized_text_hash",
            "locale_id",
            name="uq_prompts_library_hash_locale",
        ),
    )
    op.create_index("ix_prompts_cluster_id", "prompts", ["prompt_cluster_id"], unique=False)
    op.create_index("ix_prompts_library_status", "prompts", ["prompt_library_id", "status"], unique=False)

    op.create_table(
        "project_prompt_bindings",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("prompt_library_id", sa.Uuid(), nullable=False),
        sa.Column("binding_scope", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.ForeignKeyConstraint(["prompt_library_id"], ["prompt_libraries.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id",
            "prompt_library_id",
            name="uq_project_prompt_bindings_project_library",
        ),
    )

    op.create_table(
        "schedules",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("audit_profile_id", sa.Uuid(), nullable=False),
        sa.Column("cron_expr", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("next_run_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_run_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=True),
        sa.Column("updated_by", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["audit_profile_id"], ["audit_profiles.id"]),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_schedules_status_next_run_at", "schedules", ["status", "next_run_at"], unique=False)
    op.create_index("ix_schedules_project_id", "schedules", ["project_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_schedules_project_id", table_name="schedules")
    op.drop_index("ix_schedules_status_next_run_at", table_name="schedules")
    op.drop_table("schedules")

    op.drop_table("project_prompt_bindings")

    op.drop_index("ix_prompts_library_status", table_name="prompts")
    op.drop_index("ix_prompts_cluster_id", table_name="prompts")
    op.drop_table("prompts")

    op.drop_index("ix_prompt_clusters_library_type", table_name="prompt_clusters")
    op.drop_table("prompt_clusters")

    op.drop_table("prompt_libraries")
    op.drop_index("ix_audit_profiles_project_status", table_name="audit_profiles")
    op.drop_table("audit_profiles")

    op.drop_index("ix_engine_configs_project_engine", table_name="engine_configs")
    op.drop_index("ix_engine_configs_workspace_engine", table_name="engine_configs")
    op.drop_table("engine_configs")

    op.drop_index("ix_competitor_domains_project_priority", table_name="competitor_domains")
    op.drop_table("competitor_domains")

    op.drop_constraint("fk_projects_primary_domain_id_tracked_domains", "projects", type_="foreignkey")
    op.drop_index("ix_tracked_domains_project_id", table_name="tracked_domains")
    op.drop_table("tracked_domains")

    op.drop_index("ix_projects_workspace_status", table_name="projects")
    op.drop_table("projects")

    op.drop_index("ix_workspace_memberships_user_id", table_name="workspace_memberships")
    op.drop_index("ix_workspace_memberships_workspace_role", table_name="workspace_memberships")
    op.drop_table("workspace_memberships")

    op.drop_table("workspaces")
    op.drop_table("engines")
    op.drop_table("users")
    op.drop_table("locales")
