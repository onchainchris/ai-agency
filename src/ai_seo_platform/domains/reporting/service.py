from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from ai_seo_platform.domains.audit_engine.service import get_audit, list_audit_warnings
from ai_seo_platform.domains.engine_observation.models import EngineVisibilityScore
from ai_seo_platform.domains.optimization_engine.models import AuditScorecard, Recommendation
from ai_seo_platform.domains.reporting.models import AuditReportArtifact, ProjectTrendSnapshot
from ai_seo_platform.storage.s3 import write_json_artifact, write_text_artifact


def list_audit_reports(db: Session, audit_run_id: uuid.UUID) -> list[AuditReportArtifact]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(AuditReportArtifact)
            .where(AuditReportArtifact.audit_run_id == audit_run_id)
            .order_by(AuditReportArtifact.generated_at.asc())
        )
    )


def list_project_trends(db: Session, project_id: uuid.UUID) -> list[ProjectTrendSnapshot]:
    return list(
        db.scalars(
            select(ProjectTrendSnapshot)
            .where(ProjectTrendSnapshot.project_id == project_id)
            .order_by(ProjectTrendSnapshot.created_at.desc())
        )
    )


def materialize_project_trend_snapshot(db: Session, audit_run_id: uuid.UUID) -> ProjectTrendSnapshot:
    run = get_audit(db, audit_run_id)
    scorecard = db.scalar(select(AuditScorecard).where(AuditScorecard.audit_run_id == audit_run_id))
    engine_visibility_scores = list(
        db.scalars(select(EngineVisibilityScore).where(EngineVisibilityScore.audit_run_id == audit_run_id))
    )
    visibility_score = (
        sum(float(item.visibility_score) for item in engine_visibility_scores) / len(engine_visibility_scores)
        if engine_visibility_scores
        else 0.0
    )
    recommendations = list(
        db.scalars(select(Recommendation).where(Recommendation.audit_run_id == audit_run_id))
    )
    warnings = list_audit_warnings(db, audit_run_id)

    trend = db.scalar(
        select(ProjectTrendSnapshot).where(
            ProjectTrendSnapshot.project_id == run.project_id,
            ProjectTrendSnapshot.audit_run_id == audit_run_id,
        )
    )
    if trend is None:
        trend = ProjectTrendSnapshot(project_id=run.project_id, audit_run_id=audit_run_id)
        db.add(trend)
    trend.overall_score = None if scorecard is None else str(scorecard.overall_score)
    trend.visibility_score = f"{visibility_score:.2f}"
    trend.issue_count = 0 if scorecard is None else scorecard.issue_count
    trend.recommendation_count = len(recommendations)
    trend.page_count = 0 if scorecard is None else scorecard.page_count
    trend.snapshot_payload_json = {"warning_count": len(warnings)}
    db.commit()
    db.refresh(trend)
    return trend


def materialize_audit_report(db: Session, audit_run_id: uuid.UUID) -> AuditReportArtifact:
    run = get_audit(db, audit_run_id)
    scorecard = db.scalar(select(AuditScorecard).where(AuditScorecard.audit_run_id == audit_run_id))
    recommendations = list(
        db.scalars(
            select(Recommendation)
            .where(Recommendation.audit_run_id == audit_run_id)
            .order_by(Recommendation.priority.asc())
        )
    )
    warnings = list_audit_warnings(db, audit_run_id)

    title = f"Audit Summary {audit_run_id}"
    summary_lines = [
        f"Audit run: {audit_run_id}",
        f"Status: {run.status}",
        f"Pages scored: {0 if scorecard is None else scorecard.page_count}",
        f"Overall score: {0 if scorecard is None else scorecard.overall_score}",
        f"Visibility score: {0 if scorecard is None else scorecard.score_payload_json.get('average_visibility_score', 0) if scorecard.score_payload_json else 0}",
        f"Recommendations: {len(recommendations)}",
        f"Warnings: {len(warnings)}",
    ]

    artifact = db.scalar(
        select(AuditReportArtifact).where(
            AuditReportArtifact.audit_run_id == audit_run_id,
            AuditReportArtifact.report_type == "audit_summary",
            AuditReportArtifact.format == "markdown",
        )
    )
    if artifact is None:
        artifact = AuditReportArtifact(
            audit_run_id=audit_run_id,
            report_type="audit_summary",
            format="markdown",
            title=title,
        )
        db.add(artifact)

    artifact.status = "generated"
    artifact.artifact_uri = write_text_artifact(
        str(audit_run_id),
        "reports",
        "audit-summary.md",
        "\n".join(summary_lines),
    )
    artifact.title = title
    artifact.summary_text = "\n".join(summary_lines)
    artifact.report_payload_json = {
        "scorecard": None
        if scorecard is None
        else {
            "page_count": scorecard.page_count,
            "issue_count": scorecard.issue_count,
            "overall_score": str(scorecard.overall_score),
        },
        "recommendations": [
            {
                "code": item.code,
                "priority": item.priority,
                "title": item.title,
                "affected_page_count": item.affected_page_count,
            }
            for item in recommendations[:10]
        ],
        "warnings": [
            {"code": item.code, "severity": item.severity, "message": item.message}
            for item in warnings[:20]
        ],
    }
    artifact.generated_at = datetime.now(UTC)
    db.commit()
    db.refresh(artifact)
    write_json_artifact(str(audit_run_id), "reports", "audit-summary.json", artifact.report_payload_json or {})
    materialize_project_trend_snapshot(db, audit_run_id)
    return artifact
