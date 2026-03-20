from __future__ import annotations

import uuid
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from ai_seo_platform.domains.audit_engine.service import advance_audit_stage, get_audit
from ai_seo_platform.domains.engine_observation.models import EngineVisibilityScore
from ai_seo_platform.domains.engine_observation.service import run_prompt_observation_for_audit
from ai_seo_platform.domains.optimization_engine.models import (
    AuditScorecard,
    DomainScore,
    PageFeatureSet,
    PageIssue,
    PageScore,
    Recommendation,
    ValidationPlan,
)
from ai_seo_platform.domains.reporting.service import materialize_audit_report
from ai_seo_platform.domains.site_intelligence.models import PageSnapshot, RenderArtifact
from ai_seo_platform.domains.site_intelligence.service import render_pages_for_audit


def _bool_score(flag: bool, weight: float) -> float:
    return weight if flag else 0.0


def _to_decimal(value: float) -> Decimal:
    return Decimal(f"{value:.2f}")


def _page_issue_templates(snapshot: PageSnapshot, metadata: dict) -> list[dict]:
    issues: list[dict] = []
    heading_count = len(metadata.get("headers", []))
    h1_count = int(metadata.get("h1_count", 0) or 0)
    word_count = int(metadata.get("word_count", 0) or 0)
    answer_first_score = int(metadata.get("answer_first_score", 0) or 0)
    faq_count = int(metadata.get("faq_count", 0) or 0)
    list_count = int(metadata.get("list_count", 0) or 0)
    table_count = int(metadata.get("table_count", 0) or 0)
    schema_types = metadata.get("schema_types", [])

    if snapshot.status_code != 200:
        issues.append(
            {
                "category": "technical",
                "code": "non_200_status",
                "severity": "high",
                "message": f"Page returned status {snapshot.status_code}.",
                "recommendation_hint": "Fix the response status or redirects so the page resolves with HTTP 200.",
                "evidence_json": {"status_code": snapshot.status_code},
            }
        )
    if not snapshot.is_html:
        issues.append(
            {
                "category": "technical",
                "code": "non_html_page",
                "severity": "high",
                "message": "Fetched resource is not HTML content.",
                "recommendation_hint": "Ensure important landing pages render HTML documents that crawlers can parse.",
                "evidence_json": {"content_type": snapshot.content_type},
            }
        )
    if not snapshot.title:
        issues.append(
            {
                "category": "content",
                "code": "missing_title",
                "severity": "high",
                "message": "Page is missing a title element.",
                "recommendation_hint": "Add a unique, query-aligned title tag to the page.",
                "evidence_json": None,
            }
        )
    if not snapshot.meta_description:
        issues.append(
            {
                "category": "content",
                "code": "missing_meta_description",
                "severity": "medium",
                "message": "Page is missing a meta description.",
                "recommendation_hint": "Add a concise meta description summarizing the page intent.",
                "evidence_json": None,
            }
        )
    if not snapshot.canonical_url:
        issues.append(
            {
                "category": "technical",
                "code": "missing_canonical",
                "severity": "medium",
                "message": "Page is missing a canonical URL.",
                "recommendation_hint": "Add a self-referencing canonical tag for stable indexing signals.",
                "evidence_json": None,
            }
        )
    if h1_count == 0:
        issues.append(
            {
                "category": "content",
                "code": "missing_h1",
                "severity": "high",
                "message": "Page does not expose an H1 heading.",
                "recommendation_hint": "Add a single clear H1 that matches the main page intent.",
                "evidence_json": {"heading_count": heading_count},
            }
        )
    if word_count < 150:
        issues.append(
            {
                "category": "extractability",
                "code": "thin_content",
                "severity": "medium",
                "message": "Page content is thin for AI extractability.",
                "recommendation_hint": "Expand the page with answer-first copy, key facts, and structured sections.",
                "evidence_json": {"word_count": word_count},
            }
        )
    if heading_count < 2 and snapshot.is_html:
        issues.append(
            {
                "category": "extractability",
                "code": "weak_heading_structure",
                "severity": "medium",
                "message": "Page has limited heading structure.",
                "recommendation_hint": "Add descriptive H2/H3 sections for key subtopics and FAQs.",
                "evidence_json": {"heading_count": heading_count},
            }
        )
    if answer_first_score < 40 and snapshot.is_html:
        issues.append(
            {
                "category": "extractability",
                "code": "weak_answer_first_intro",
                "severity": "medium",
                "message": "Page intro is weak for direct answer extraction.",
                "recommendation_hint": "Rewrite the opening section to answer the primary intent in the first paragraph.",
                "evidence_json": {"answer_first_score": answer_first_score},
            }
        )
    if not schema_types and snapshot.is_html:
        issues.append(
            {
                "category": "technical",
                "code": "missing_schema",
                "severity": "low",
                "message": "Page does not expose recognizable structured data.",
                "recommendation_hint": "Add schema that matches visible page content, such as Organization, Product, or FAQPage.",
                "evidence_json": None,
            }
        )
    if faq_count == 0 and list_count == 0 and table_count == 0 and word_count > 200:
        issues.append(
            {
                "category": "extractability",
                "code": "low_structured_content",
                "severity": "low",
                "message": "Page lacks structured blocks like FAQs, lists, or tables.",
                "recommendation_hint": "Add FAQs, comparison lists, or simple tables to make passages easier to cite.",
                "evidence_json": {
                    "faq_count": faq_count,
                    "list_count": list_count,
                    "table_count": table_count,
                },
            }
        )

    return issues


def list_page_features(db: Session, audit_run_id: uuid.UUID) -> list[PageFeatureSet]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PageFeatureSet)
            .where(PageFeatureSet.audit_run_id == audit_run_id)
            .order_by(PageFeatureSet.created_at.asc())
        )
    )


def list_page_issues(db: Session, audit_run_id: uuid.UUID) -> list[PageIssue]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PageIssue)
            .where(PageIssue.audit_run_id == audit_run_id)
            .order_by(PageIssue.severity.asc(), PageIssue.created_at.asc())
        )
    )


def list_page_scores(db: Session, audit_run_id: uuid.UUID) -> list[PageScore]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PageScore)
            .where(PageScore.audit_run_id == audit_run_id)
            .order_by(PageScore.overall_score.desc(), PageScore.created_at.asc())
        )
    )


def list_domain_scores(db: Session, audit_run_id: uuid.UUID) -> list[DomainScore]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(DomainScore)
            .where(DomainScore.audit_run_id == audit_run_id)
            .order_by(DomainScore.overall_score.desc(), DomainScore.created_at.asc())
        )
    )


def get_audit_scorecard(db: Session, audit_run_id: uuid.UUID) -> AuditScorecard | None:
    get_audit(db, audit_run_id)
    return db.scalar(select(AuditScorecard).where(AuditScorecard.audit_run_id == audit_run_id))


def list_recommendations(db: Session, audit_run_id: uuid.UUID) -> list[Recommendation]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(Recommendation)
            .where(Recommendation.audit_run_id == audit_run_id)
            .order_by(Recommendation.priority.asc(), Recommendation.created_at.asc())
        )
    )


def list_validation_plans(db: Session, audit_run_id: uuid.UUID) -> list[ValidationPlan]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(ValidationPlan)
            .where(ValidationPlan.audit_run_id == audit_run_id)
            .order_by(ValidationPlan.created_at.asc())
        )
    )


def extract_features_for_audit(db: Session, audit_run_id: uuid.UUID) -> int:
    get_audit(db, audit_run_id)
    snapshots = list(
        db.scalars(select(PageSnapshot).where(PageSnapshot.audit_run_id == audit_run_id))
    )
    render_artifacts = {
        item.page_snapshot_id: item
        for item in db.scalars(select(RenderArtifact).where(RenderArtifact.audit_run_id == audit_run_id))
    }
    processed = 0
    for snapshot in snapshots:
        metadata = snapshot.extracted_metadata_json or {}
        render = render_artifacts.get(snapshot.id)
        heading_count = len(metadata.get("headers", []))
        word_count = int(metadata.get("word_count", 0) or 0)
        internal_link_count = int(metadata.get("internal_link_count", 0) or 0)
        h1_count = int(metadata.get("h1_count", 0) or 0)
        freshness_signal = bool(snapshot.meta_description and any(token in snapshot.meta_description.lower() for token in ("202", "updated", "new")))
        answer_first_score = 100 if word_count >= 150 and bool(snapshot.meta_description) else 40 if word_count >= 80 else 10
        faq_count = int(metadata.get("faq_count", 0) or 0)
        list_count = int(metadata.get("list_count", 0) or 0)
        table_count = int(metadata.get("table_count", 0) or 0)
        schema_type_list = metadata.get("schema_types", [])

        feature = db.scalar(
            select(PageFeatureSet).where(PageFeatureSet.page_snapshot_id == snapshot.id)
        )
        if feature is None:
            feature = PageFeatureSet(audit_run_id=audit_run_id, page_snapshot_id=snapshot.id, url=snapshot.url)
            db.add(feature)

        feature.url = snapshot.url
        feature.status_code_ok = snapshot.status_code == 200
        feature.is_html = snapshot.is_html
        feature.title_present = bool(snapshot.title)
        feature.meta_description_present = bool(snapshot.meta_description)
        feature.canonical_present = bool(snapshot.canonical_url)
        feature.h1_present = h1_count > 0
        feature.heading_count = heading_count
        feature.word_count = word_count
        feature.internal_link_count = internal_link_count
        feature.freshness_signal = freshness_signal
        feature.feature_payload_json = {
            **metadata,
            "answer_first_score": answer_first_score,
            "faq_count": faq_count,
            "list_count": list_count,
            "table_count": table_count,
            "schema_types": schema_type_list,
            "render_status": None if render is None else render.status,
            "content_parity_status": None if render is None else render.content_parity_status,
            "source_used": "rendered" if render and not render.used_fallback else "raw",
        }

        db.execute(delete(PageIssue).where(PageIssue.audit_run_id == audit_run_id, PageIssue.page_snapshot_id == snapshot.id))
        for issue_template in _page_issue_templates(snapshot, metadata):
            db.add(
                PageIssue(
                    audit_run_id=audit_run_id,
                    page_snapshot_id=snapshot.id,
                    category=issue_template["category"],
                    code=issue_template["code"],
                    severity=issue_template["severity"],
                    message=issue_template["message"],
                    recommendation_hint=issue_template["recommendation_hint"],
                    evidence_json=issue_template["evidence_json"],
                    status="open",
                )
            )
        processed += 1

    db.commit()
    return processed


def compute_scores_for_audit(db: Session, audit_run_id: uuid.UUID) -> AuditScorecard:
    run = get_audit(db, audit_run_id)
    features = list(
        db.scalars(select(PageFeatureSet).where(PageFeatureSet.audit_run_id == audit_run_id))
    )
    snapshots = {
        item.id: item
        for item in db.scalars(select(PageSnapshot).where(PageSnapshot.audit_run_id == audit_run_id))
    }
    total_eligibility = 0.0
    total_extractability = 0.0
    by_domain: dict[uuid.UUID | None, dict[str, float | int | str]] = {}

    for feature in features:
        eligibility = (
            _bool_score(feature.status_code_ok, 35.0)
            + _bool_score(feature.is_html, 20.0)
            + _bool_score(feature.title_present, 15.0)
            + _bool_score(feature.meta_description_present, 10.0)
            + _bool_score(feature.canonical_present, 20.0)
        )
        extractability = (
            _bool_score(feature.h1_present, 20.0)
            + min(feature.heading_count * 7.5, 20.0)
            + min(feature.word_count / 20.0, 30.0)
            + min(feature.internal_link_count * 2.5, 10.0)
            + _bool_score(feature.freshness_signal, 10.0)
            + _bool_score(feature.meta_description_present, 10.0)
        )
        overall = (eligibility * 0.5) + (extractability * 0.5)

        score = db.scalar(select(PageScore).where(PageScore.page_snapshot_id == feature.page_snapshot_id))
        if score is None:
            score = PageScore(
                audit_run_id=audit_run_id,
                page_snapshot_id=feature.page_snapshot_id,
                scoring_model_version_id=run.scoring_model_version_id,
                url=feature.url,
            )
            db.add(score)

        score.scoring_model_version_id = run.scoring_model_version_id
        score.url = feature.url
        score.eligibility_score = _to_decimal(eligibility)
        score.extractability_score = _to_decimal(extractability)
        score.overall_score = _to_decimal(overall)
        score.diagnostics_json = {
            "status_code_ok": feature.status_code_ok,
            "is_html": feature.is_html,
            "heading_count": feature.heading_count,
            "word_count": feature.word_count,
            "internal_link_count": feature.internal_link_count,
        }

        total_eligibility += eligibility
        total_extractability += extractability
        snapshot = snapshots.get(feature.page_snapshot_id)
        tracked_domain_id = None if snapshot is None else snapshot.tracked_domain_id
        domain_key = tracked_domain_id
        if domain_key not in by_domain:
            normalized_domain = "unknown"
            if snapshot is not None and snapshot.final_url:
                normalized_domain = snapshot.final_url.split("/")[2]
            elif snapshot is not None:
                normalized_domain = snapshot.url.split("/")[2]
            by_domain[domain_key] = {
                "normalized_domain": normalized_domain,
                "page_count": 0,
                "eligibility_total": 0.0,
                "extractability_total": 0.0,
            }
        entry = by_domain[domain_key]
        entry["page_count"] = int(entry["page_count"]) + 1
        entry["eligibility_total"] = float(entry["eligibility_total"]) + eligibility
        entry["extractability_total"] = float(entry["extractability_total"]) + extractability

    issue_count = int(
        db.scalar(
            select(func.count()).select_from(PageIssue).where(PageIssue.audit_run_id == audit_run_id)
        )
        or 0
    )
    for tracked_domain_id, aggregate in by_domain.items():
        page_count_for_domain = int(aggregate["page_count"])
        eligibility_avg = float(aggregate["eligibility_total"]) / page_count_for_domain
        extractability_avg = float(aggregate["extractability_total"]) / page_count_for_domain
        overall_domain = (eligibility_avg * 0.5) + (extractability_avg * 0.5)

        domain_score = db.scalar(
            select(DomainScore).where(
                DomainScore.audit_run_id == audit_run_id,
                DomainScore.tracked_domain_id == tracked_domain_id,
            )
        )
        if domain_score is None:
            domain_score = DomainScore(audit_run_id=audit_run_id, tracked_domain_id=tracked_domain_id)
            db.add(domain_score)
        domain_score.scoring_model_version_id = run.scoring_model_version_id
        domain_score.normalized_domain = str(aggregate["normalized_domain"])
        domain_score.page_count = page_count_for_domain
        domain_score.average_eligibility_score = _to_decimal(eligibility_avg)
        domain_score.average_extractability_score = _to_decimal(extractability_avg)
        domain_score.overall_score = _to_decimal(overall_domain)
        domain_score.diagnostics_json = {"page_count": page_count_for_domain}

    page_count = len(features)
    average_eligibility = total_eligibility / page_count if page_count else 0.0
    average_extractability = total_extractability / page_count if page_count else 0.0
    engine_visibility_scores = list(
        db.scalars(select(EngineVisibilityScore).where(EngineVisibilityScore.audit_run_id == audit_run_id))
    )
    average_visibility = (
        sum(float(item.visibility_score) for item in engine_visibility_scores) / len(engine_visibility_scores)
        if engine_visibility_scores
        else 0.0
    )
    overall_score = (
        (average_eligibility * 0.35)
        + (average_extractability * 0.35)
        + (average_visibility * 0.30)
    )

    scorecard = db.scalar(select(AuditScorecard).where(AuditScorecard.audit_run_id == audit_run_id))
    if scorecard is None:
        scorecard = AuditScorecard(audit_run_id=audit_run_id)
        db.add(scorecard)
    scorecard.scoring_model_version_id = run.scoring_model_version_id
    scorecard.page_count = page_count
    scorecard.issue_count = issue_count
    scorecard.average_eligibility_score = _to_decimal(average_eligibility)
    scorecard.average_extractability_score = _to_decimal(average_extractability)
    scorecard.overall_score = _to_decimal(overall_score)
    scorecard.score_payload_json = {
        "page_count": page_count,
        "issue_count": issue_count,
        "average_visibility_score": _to_decimal(average_visibility),
    }

    db.commit()
    return scorecard


RECOMMENDATION_CATALOG = {
    "missing_title": {
        "title": "Add unique title tags to priority pages",
        "summary": "Pages without titles are weak candidates for indexing and citations.",
        "category": "content",
        "priority": 10,
        "effort": "low",
        "confidence_score": 0.95,
    },
    "missing_meta_description": {
        "title": "Add concise meta descriptions",
        "summary": "Missing descriptions reduce snippet clarity and weaken extractability context.",
        "category": "content",
        "priority": 30,
        "effort": "low",
        "confidence_score": 0.85,
    },
    "missing_canonical": {
        "title": "Add canonical tags to important pages",
        "summary": "Canonical signals help search systems consolidate the correct URL for retrieval.",
        "category": "technical",
        "priority": 20,
        "effort": "low",
        "confidence_score": 0.9,
    },
    "missing_h1": {
        "title": "Add a clear H1 to each important page",
        "summary": "A missing H1 weakens page intent clarity for crawlers and AI systems.",
        "category": "content",
        "priority": 15,
        "effort": "low",
        "confidence_score": 0.9,
    },
    "thin_content": {
        "title": "Expand thin pages with answer-first content",
        "summary": "Thin pages are less likely to be extracted, quoted, or cited.",
        "category": "extractability",
        "priority": 25,
        "effort": "medium",
        "confidence_score": 0.85,
    },
    "weak_heading_structure": {
        "title": "Improve section structure with H2/H3 subheads",
        "summary": "Structured headings improve passage extraction and answer chunking.",
        "category": "extractability",
        "priority": 35,
        "effort": "medium",
        "confidence_score": 0.8,
    },
    "non_200_status": {
        "title": "Resolve non-200 pages in the crawl set",
        "summary": "Pages returning non-200 responses are unlikely to contribute to AI visibility.",
        "category": "technical",
        "priority": 5,
        "effort": "medium",
        "confidence_score": 0.98,
    },
    "non_html_page": {
        "title": "Ensure key landing pages are HTML documents",
        "summary": "Non-HTML resources are poor candidates for content extraction and citation.",
        "category": "technical",
        "priority": 8,
        "effort": "medium",
        "confidence_score": 0.96,
    },
    "weak_answer_first_intro": {
        "title": "Rewrite intros to answer the query immediately",
        "summary": "Answer-first intros improve extraction, citation likelihood, and AI summary quality.",
        "category": "extractability",
        "priority": 18,
        "effort": "medium",
        "confidence_score": 0.9,
    },
    "missing_schema": {
        "title": "Add visible-content-aligned schema markup",
        "summary": "Structured data helps search systems understand entity and content type signals.",
        "category": "technical",
        "priority": 40,
        "effort": "medium",
        "confidence_score": 0.78,
    },
    "low_structured_content": {
        "title": "Add FAQs, lists, or tables to key pages",
        "summary": "Structured content blocks improve passage chunking and citation readiness.",
        "category": "extractability",
        "priority": 28,
        "effort": "medium",
        "confidence_score": 0.82,
    },
}


def generate_recommendations_for_audit(db: Session, audit_run_id: uuid.UUID) -> int:
    run = get_audit(db, audit_run_id)
    issues = list(db.scalars(select(PageIssue).where(PageIssue.audit_run_id == audit_run_id)))
    counts: dict[str, int] = {}
    for issue in issues:
        counts[issue.code] = counts.get(issue.code, 0) + 1

    for code, count in counts.items():
        config = RECOMMENDATION_CATALOG.get(code)
        if config is None:
            continue

        recommendation = db.scalar(
            select(Recommendation).where(
                Recommendation.audit_run_id == audit_run_id,
                Recommendation.code == code,
            )
        )
        if recommendation is None:
            recommendation = Recommendation(audit_run_id=audit_run_id, code=code, category=config["category"])
            db.add(recommendation)

        recommendation.recommendation_rule_version_id = run.recommendation_rule_version_id
        recommendation.category = config["category"]
        recommendation.priority = config["priority"]
        recommendation.title = config["title"]
        recommendation.summary = config["summary"]
        recommendation.rationale = f"{count} page(s) in this audit triggered `{code}`."
        recommendation.target_scope = "page"
        recommendation.affected_page_count = count
        recommendation.effort = config["effort"]
        recommendation.confidence_score = _to_decimal(config["confidence_score"])
        recommendation.recommendation_payload_json = {"issue_code": code, "affected_page_count": count}
        recommendation.status = "open"
        recommendation.generated_at = datetime.now(UTC)

        validation_plan = db.scalar(
            select(ValidationPlan).where(
                ValidationPlan.audit_run_id == audit_run_id,
                ValidationPlan.recommendation_id == recommendation.id,
            )
        )
        if validation_plan is None:
            validation_plan = ValidationPlan(
                audit_run_id=audit_run_id,
                recommendation_id=recommendation.id,
            )
            db.add(validation_plan)
        validation_plan.metric_name = (
            "citation_rate" if config["category"] in {"extractability", "content"} else "issue_resolution_rate"
        )
        validation_plan.baseline_value = str(count)
        validation_plan.target_value = "improve"
        validation_plan.check_after_days = 21 if config["category"] in {"extractability", "content"} else 7
        validation_plan.measure_scope = "audit"
        validation_plan.instructions = (
            f"Re-run the audit after applying the recommendation for `{code}` and compare the affected pages."
        )
        validation_plan.status = "planned"
        validation_plan.validation_payload_json = {"issue_code": code, "affected_page_count": count}

    db.commit()
    return len(counts)


def run_post_crawl_pipeline(db: Session, audit_run_id: uuid.UUID):
    run = get_audit(db, audit_run_id)
    if run.status == "rendering":
        render_pages_for_audit(db, audit_run_id)
        advance_audit_stage(
            db,
            audit_id=audit_run_id,
            from_stage="rendering",
            to_stage="extracting_features",
            run_status="extracting_features",
            message="Rendering stage finalized and feature extraction started.",
        )
        run = get_audit(db, audit_run_id)

    if run.status == "extracting_features":
        extract_features_for_audit(db, audit_run_id)
        advance_audit_stage(
            db,
            audit_id=audit_run_id,
            from_stage="extracting_features",
            to_stage="running_prompts",
            run_status="running_prompts",
            message="Page feature extraction completed and prompt observation started.",
        )
        run = get_audit(db, audit_run_id)

    if run.status == "running_prompts":
        run_prompt_observation_for_audit(db, audit_run_id)
        advance_audit_stage(
            db,
            audit_id=audit_run_id,
            from_stage="running_prompts",
            to_stage="scoring",
            run_status="scoring",
            message="Prompt observation completed and scoring started.",
        )
        run = get_audit(db, audit_run_id)

    if run.status == "scoring":
        compute_scores_for_audit(db, audit_run_id)
        advance_audit_stage(
            db,
            audit_id=audit_run_id,
            from_stage="scoring",
            to_stage="generating_optimization",
            run_status="generating_optimization",
            message="Scoring completed and optimization generation started.",
        )
        run = get_audit(db, audit_run_id)

    if run.status == "generating_optimization":
        generate_recommendations_for_audit(db, audit_run_id)
        advance_audit_stage(
            db,
            audit_id=audit_run_id,
            from_stage="generating_optimization",
            to_stage="materializing_reports",
            run_status="materializing_reports",
            message="Recommendations generated and audit report materialization started.",
        )
        run = get_audit(db, audit_run_id)

    if run.status == "materializing_reports":
        materialize_audit_report(db, audit_run_id)
        advance_audit_stage(
            db,
            audit_id=audit_run_id,
            from_stage="materializing_reports",
            to_stage=None,
            run_status="completed",
            message="Audit materialization completed.",
        )

    return get_audit(db, audit_run_id)
