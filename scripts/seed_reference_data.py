from __future__ import annotations

from sqlalchemy import select

from ai_seo_platform.db.session import SessionLocal
from ai_seo_platform.domains.audit_engine.models import (
    RecommendationRuleVersion,
    ScoringModelVersion,
    ValidationPolicyVersion,
)
from ai_seo_platform.domains.project_control.models import Engine, Locale, User, Workspace, WorkspaceMembership


def ensure_locale(db, code: str, country: str, language: str, timezone: str) -> Locale:
    locale = db.scalar(select(Locale).where(Locale.code == code))
    if locale:
        return locale
    locale = Locale(code=code, country_code=country, language_code=language, timezone=timezone)
    db.add(locale)
    db.flush()
    return locale


def ensure_engine(db, key: str, display_name: str, supports_citations: bool, supports_locale: bool, supports_repeat_runs: bool) -> Engine:
    engine = db.scalar(select(Engine).where(Engine.key == key))
    if engine:
        return engine
    engine = Engine(
        key=key,
        display_name=display_name,
        supports_citations=supports_citations,
        supports_locale=supports_locale,
        supports_repeat_runs=supports_repeat_runs,
    )
    db.add(engine)
    db.flush()
    return engine


def ensure_scoring_model_version(db, version_key: str, description: str, weights_json: dict) -> ScoringModelVersion:
    model = db.scalar(select(ScoringModelVersion).where(ScoringModelVersion.version_key == version_key))
    if model:
        return model
    model = ScoringModelVersion(
        version_key=version_key,
        status="active",
        description=description,
        weights_json=weights_json,
    )
    db.add(model)
    db.flush()
    return model


def ensure_recommendation_rule_version(
    db, version_key: str, description: str, ruleset_artifact_uri: str
) -> RecommendationRuleVersion:
    model = db.scalar(
        select(RecommendationRuleVersion).where(RecommendationRuleVersion.version_key == version_key)
    )
    if model:
        return model
    model = RecommendationRuleVersion(
        version_key=version_key,
        status="active",
        description=description,
        ruleset_artifact_uri=ruleset_artifact_uri,
    )
    db.add(model)
    db.flush()
    return model


def ensure_validation_policy_version(
    db, version_key: str, description: str, policy_json: dict
) -> ValidationPolicyVersion:
    model = db.scalar(select(ValidationPolicyVersion).where(ValidationPolicyVersion.version_key == version_key))
    if model:
        return model
    model = ValidationPolicyVersion(
        version_key=version_key,
        status="active",
        description=description,
        policy_json=policy_json,
    )
    db.add(model)
    db.flush()
    return model


def main() -> None:
    db = SessionLocal()
    try:
        en_us = ensure_locale(db, "en-US", "US", "en", "UTC")
        ensure_locale(db, "ro-RO", "RO", "ro", "Europe/Bucharest")

        ensure_engine(db, "openai_search", "OpenAI Search", True, True, True)
        ensure_engine(db, "anthropic_search", "Anthropic Search", True, True, True)
        ensure_engine(db, "google_ai", "Google AI", True, True, False)
        ensure_engine(db, "bing_copilot", "Bing Copilot", True, True, False)
        ensure_scoring_model_version(
            db,
            "v1.0.0",
            "Initial eligibility and extractability scoring weights for local development.",
            {
                "eligibility": 0.5,
                "extractability": 0.5,
                "components": {"crawl_access": 0.3, "discovery": 0.2, "answer_first": 0.2},
            },
        )
        ensure_recommendation_rule_version(
            db,
            "v1.0.0",
            "Initial deterministic optimization ruleset placeholder.",
            "s3://ai-seo-platform-local/system/recommendation-rules/v1.0.0.json",
        )
        ensure_validation_policy_version(
            db,
            "v1.0.0",
            "Initial validation windows and remeasurement defaults.",
            {"technical_fix_days": 7, "content_fix_days": 14, "ai_visibility_days": 21},
        )

        user = db.scalar(select(User).where(User.email == "admin@example.com"))
        if user is None:
            user = User(email="admin@example.com", full_name="Local Admin", status="active")
            db.add(user)
            db.flush()

        workspace = db.scalar(select(Workspace).where(Workspace.slug == "local-dev"))
        if workspace is None:
            workspace = Workspace(
                name="Local Dev Workspace",
                slug="local-dev",
                status="active",
                default_locale_id=en_us.id,
            )
            db.add(workspace)
            db.flush()

        membership = db.scalar(
            select(WorkspaceMembership).where(
                WorkspaceMembership.workspace_id == workspace.id,
                WorkspaceMembership.user_id == user.id,
            )
        )
        if membership is None:
            db.add(
                WorkspaceMembership(
                    workspace_id=workspace.id,
                    user_id=user.id,
                    role="workspace_admin",
                    status="active",
                )
            )

        db.commit()
        print(f"seeded workspace={workspace.id} user={user.id}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
