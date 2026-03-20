from __future__ import annotations

import re
import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ai_seo_platform.domains.audit_engine.models import AuditRunEngine, AuditRunLocale
from ai_seo_platform.domains.audit_engine.service import get_audit
from ai_seo_platform.domains.engine_observation.models import (
    EngineVisibilityScore,
    PromptCitation,
    PromptMention,
    PromptRun,
    PromptVisibilityScore,
)
from ai_seo_platform.domains.project_control.models import (
    CompetitorDomain,
    Engine,
    Prompt,
    PromptCluster,
    TrackedDomain,
)
from ai_seo_platform.domains.site_intelligence.models import PageSnapshot, RenderArtifact
from ai_seo_platform.storage.s3 import write_json_artifact


TOKEN_RE = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class AdapterCitation:
    domain: str
    url: str | None
    title: str | None
    is_target_domain: bool


@dataclass(frozen=True)
class AdapterResult:
    adapter_key: str
    execution_mode: str
    grounded: bool
    response_text: str
    citations: list[AdapterCitation]
    mentions: list[str]


def _tokenize(value: str | None) -> set[str]:
    if not value:
        return set()
    return set(TOKEN_RE.findall(value.lower()))


def _to_decimal(value: float) -> Decimal:
    return Decimal(f"{value:.2f}")


def list_prompt_runs(db: Session, audit_run_id: uuid.UUID) -> list[PromptRun]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PromptRun)
            .where(PromptRun.audit_run_id == audit_run_id)
            .order_by(PromptRun.created_at.asc())
        )
    )


def get_prompt_run(db: Session, prompt_run_id: uuid.UUID) -> PromptRun:
    record = db.get(PromptRun, prompt_run_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"PromptRun {prompt_run_id} not found",
        )
    return record


def list_citations_for_prompt_run(db: Session, prompt_run_id: uuid.UUID) -> list[PromptCitation]:
    get_prompt_run(db, prompt_run_id)
    return list(
        db.scalars(
            select(PromptCitation)
            .where(PromptCitation.prompt_run_id == prompt_run_id)
            .order_by(PromptCitation.position.asc())
        )
    )


def list_prompt_citations(db: Session, audit_run_id: uuid.UUID) -> list[PromptCitation]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PromptCitation)
            .join(PromptRun, PromptCitation.prompt_run_id == PromptRun.id)
            .where(PromptRun.audit_run_id == audit_run_id)
            .order_by(PromptRun.created_at.asc(), PromptCitation.position.asc())
        )
    )


def list_prompt_mentions(db: Session, audit_run_id: uuid.UUID) -> list[PromptMention]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PromptMention)
            .join(PromptRun, PromptMention.prompt_run_id == PromptRun.id)
            .where(PromptRun.audit_run_id == audit_run_id)
            .order_by(PromptRun.created_at.asc(), PromptMention.created_at.asc())
        )
    )


def list_prompt_visibility_scores(db: Session, audit_run_id: uuid.UUID) -> list[PromptVisibilityScore]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PromptVisibilityScore)
            .where(PromptVisibilityScore.audit_run_id == audit_run_id)
            .order_by(PromptVisibilityScore.visibility_score.desc(), PromptVisibilityScore.created_at.asc())
        )
    )


def list_engine_visibility_scores(db: Session, audit_run_id: uuid.UUID) -> list[EngineVisibilityScore]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(EngineVisibilityScore)
            .where(EngineVisibilityScore.audit_run_id == audit_run_id)
            .order_by(EngineVisibilityScore.visibility_score.desc(), EngineVisibilityScore.created_at.asc())
        )
    )


def _get_audit_prompts(db: Session, audit_run_id: uuid.UUID) -> list[Prompt]:
    run = get_audit(db, audit_run_id)
    frozen = run.frozen_config_json or {}
    prompt_library_ids = [uuid.UUID(item) for item in frozen.get("prompt_library_ids", [])]
    if not prompt_library_ids:
        return []
    return list(
        db.scalars(
            select(Prompt)
            .where(Prompt.prompt_library_id.in_(prompt_library_ids), Prompt.status == "active")
            .order_by(Prompt.created_at.asc())
        )
    )


def _get_audit_target_domain(db: Session, audit_run_id: uuid.UUID) -> TrackedDomain | None:
    run = get_audit(db, audit_run_id)
    frozen = run.frozen_config_json or {}
    tracked_domain_ids = [uuid.UUID(item) for item in frozen.get("tracked_domain_ids", [])]
    if tracked_domain_ids:
        return db.scalar(
            select(TrackedDomain).where(TrackedDomain.id == tracked_domain_ids[0])
        )
    return None


def _get_competitor_domains(db: Session, audit_run_id: uuid.UUID) -> list[CompetitorDomain]:
    run = get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(CompetitorDomain)
            .where(CompetitorDomain.project_id == run.project_id, CompetitorDomain.status == "active")
            .order_by(CompetitorDomain.priority.asc(), CompetitorDomain.created_at.asc())
        )
    )


def _get_page_documents(db: Session, audit_run_id: uuid.UUID) -> list[dict]:
    snapshots = list(
        db.scalars(
            select(PageSnapshot).where(PageSnapshot.audit_run_id == audit_run_id, PageSnapshot.is_html.is_(True))
        )
    )
    renders = {
        item.page_snapshot_id: item
        for item in db.scalars(select(RenderArtifact).where(RenderArtifact.audit_run_id == audit_run_id))
    }
    documents: list[dict] = []
    for snapshot in snapshots:
        metadata = snapshot.extracted_metadata_json or {}
        render = renders.get(snapshot.id)
        text_chunks = [snapshot.title or "", snapshot.meta_description or ""]
        text_chunks.extend(metadata.get("headers", []))
        if render and render.rendered_metadata_json:
            text_chunks.extend(render.rendered_metadata_json.get("headers", []))
        text = " ".join(chunk for chunk in text_chunks if chunk)
        documents.append(
            {
                "snapshot": snapshot,
                "render": render,
                "tokens": _tokenize(text),
                "title": snapshot.title or snapshot.url,
                "url": snapshot.final_url or snapshot.url,
            }
        )
    return documents


def _heuristic_observe_prompt(
    *,
    prompt: Prompt,
    engine: Engine,
    locale_id: uuid.UUID | None,
    target_domain: TrackedDomain | None,
    competitor_domains: list[CompetitorDomain],
    documents: list[dict],
    run_index: int,
) -> AdapterResult:
    prompt_tokens = _tokenize(prompt.text)
    scored_docs: list[tuple[float, dict]] = []
    for item in documents:
        overlap = len(prompt_tokens & item["tokens"])
        if overlap == 0:
            continue
        metadata = item["snapshot"].extracted_metadata_json or {}
        score = overlap * 10.0 + min(int(metadata.get("word_count", 0) or 0) / 50.0, 10.0)
        scored_docs.append((score, item))
    scored_docs.sort(key=lambda entry: entry[0], reverse=True)

    citations: list[AdapterCitation] = []
    mentions: list[str] = []
    if target_domain and scored_docs:
        top_docs = scored_docs[:3]
        for index, (_, item) in enumerate(top_docs, start=1):
            citations.append(
                AdapterCitation(
                    domain=target_domain.normalized_domain,
                    url=item["url"],
                    title=item["title"],
                    is_target_domain=True,
                )
            )
        mentions.append(target_domain.normalized_domain)

    commercial_tokens = {"best", "top", "compare", "vs", "alternative", "alternatives"}
    if competitor_domains and prompt_tokens & commercial_tokens:
        competitor = competitor_domains[min(run_index - 1, len(competitor_domains) - 1)]
        citations.append(
            AdapterCitation(
                domain=competitor.normalized_domain,
                url=f"https://{competitor.normalized_domain}/",
                title=competitor.display_name,
                is_target_domain=False,
            )
        )
        mentions.append(competitor.normalized_domain)

    response_text = (
        f"{engine.display_name} heuristic observation for '{prompt.text}'. "
        f"Found {len(citations)} citation candidate(s)."
    )
    return AdapterResult(
        adapter_key="heuristic-search",
        execution_mode="heuristic",
        grounded=bool(citations),
        response_text=response_text,
        citations=citations,
        mentions=mentions,
    )


def _repeat_run_count(engine: Engine) -> int:
    return 3 if engine.supports_repeat_runs else 1


def run_prompt_observation_for_audit(db: Session, audit_run_id: uuid.UUID) -> int:
    run = get_audit(db, audit_run_id)
    prompts = _get_audit_prompts(db, audit_run_id)
    if not prompts:
        return 0

    engines = list(
        db.scalars(
            select(Engine)
            .join(AuditRunEngine, AuditRunEngine.engine_id == Engine.id)
            .where(AuditRunEngine.audit_run_id == audit_run_id)
            .order_by(Engine.key.asc())
        )
    )
    locale_ids = list(
        db.scalars(select(AuditRunLocale.locale_id).where(AuditRunLocale.audit_run_id == audit_run_id))
    )
    target_domain = _get_audit_target_domain(db, audit_run_id)
    competitor_domains = _get_competitor_domains(db, audit_run_id)
    documents = _get_page_documents(db, audit_run_id)

    total_runs = 0
    for engine in engines:
        repeat_count = _repeat_run_count(engine)
        for prompt in prompts:
            applicable_locale_id = prompt.locale_id or (locale_ids[0] if locale_ids else None)
            for run_index in range(1, repeat_count + 1):
                result = _heuristic_observe_prompt(
                    prompt=prompt,
                    engine=engine,
                    locale_id=applicable_locale_id,
                    target_domain=target_domain,
                    competitor_domains=competitor_domains,
                    documents=documents,
                    run_index=run_index,
                )

                prompt_run = db.scalar(
                    select(PromptRun).where(
                        PromptRun.audit_run_id == audit_run_id,
                        PromptRun.prompt_id == prompt.id,
                        PromptRun.engine_id == engine.id,
                        PromptRun.locale_id == applicable_locale_id,
                        PromptRun.run_index == run_index,
                    )
                )
                if prompt_run is None:
                    prompt_run = PromptRun(
                        audit_run_id=audit_run_id,
                        prompt_id=prompt.id,
                        engine_id=engine.id,
                        locale_id=applicable_locale_id,
                        run_index=run_index,
                        adapter_key=result.adapter_key,
                        execution_mode=result.execution_mode,
                        prompt_text=prompt.text,
                    )
                    db.add(prompt_run)
                    db.flush()

                prompt_run.adapter_key = result.adapter_key
                prompt_run.execution_mode = result.execution_mode
                prompt_run.status = "completed"
                prompt_run.prompt_text = prompt.text
                prompt_run.grounded = result.grounded
                prompt_run.mention_target_domain = any(
                    target_domain and item == target_domain.normalized_domain for item in result.mentions
                )
                prompt_run.citation_target_domain = any(item.is_target_domain for item in result.citations)
                prompt_run.response_artifact_uri = write_json_artifact(
                    str(audit_run_id),
                    "prompt-runs",
                    f"{prompt_run.id}.json",
                    {
                        "prompt_text": prompt.text,
                        "engine_key": engine.key,
                        "response_text": result.response_text,
                        "citations": [
                            {
                                "domain": item.domain,
                                "url": item.url,
                                "title": item.title,
                                "is_target_domain": item.is_target_domain,
                            }
                            for item in result.citations
                        ],
                    },
                )
                prompt_run.response_text = result.response_text
                prompt_run.response_summary_json = {"citation_count": len(result.citations)}
                prompt_run.top_cited_domain = result.citations[0].domain if result.citations else None
                prompt_run.top_cited_url = result.citations[0].url if result.citations else None
                prompt_run.started_at = prompt_run.started_at or datetime.now(UTC)
                prompt_run.completed_at = datetime.now(UTC)
                prompt_run.error_code = None
                prompt_run.error_message = None

                db.execute(delete(PromptCitation).where(PromptCitation.prompt_run_id == prompt_run.id))
                db.execute(delete(PromptMention).where(PromptMention.prompt_run_id == prompt_run.id))

                for position, citation in enumerate(result.citations, start=1):
                    db.add(
                        PromptCitation(
                            prompt_run_id=prompt_run.id,
                            domain=citation.domain,
                            url=citation.url,
                            title=citation.title,
                            position=position,
                            source_type="citation",
                            is_target_domain=citation.is_target_domain,
                            metadata_json={"engine_key": engine.key},
                        )
                    )
                for mention in result.mentions:
                    db.add(
                        PromptMention(
                            prompt_run_id=prompt_run.id,
                            domain=mention,
                            mention_type="brand",
                            is_target_domain=bool(target_domain and mention == target_domain.normalized_domain),
                            context_text=result.response_text,
                        )
                    )
                total_runs += 1

    db.commit()
    compute_visibility_scores_for_audit(db, audit_run_id)
    return total_runs


def compute_visibility_scores_for_audit(db: Session, audit_run_id: uuid.UUID) -> None:
    get_audit(db, audit_run_id)
    prompt_runs = list_prompt_runs(db, audit_run_id)
    grouped: dict[tuple[uuid.UUID, uuid.UUID, uuid.UUID | None], list[PromptRun]] = {}
    for item in prompt_runs:
        grouped.setdefault((item.prompt_id, item.engine_id, item.locale_id), []).append(item)

    for (prompt_id, engine_id, locale_id), runs in grouped.items():
        mention_rate = sum(1 for item in runs if item.mention_target_domain) / len(runs)
        citation_rate = sum(1 for item in runs if item.citation_target_domain) / len(runs)
        run_ids = [item.id for item in runs]
        citations = list(
            db.scalars(
                select(PromptCitation).where(PromptCitation.prompt_run_id.in_(run_ids)).order_by(PromptCitation.position.asc())
            )
        )
        target_positions = [item.position for item in citations if item.is_target_domain]
        average_citation_position = (
            sum(target_positions) / len(target_positions) if target_positions else None
        )
        visibility_score = (mention_rate * 35.0) + (citation_rate * 45.0)
        if average_citation_position is not None:
            visibility_score += max(0.0, 20.0 - ((average_citation_position - 1) * 5.0))

        score = db.scalar(
            select(PromptVisibilityScore).where(
                PromptVisibilityScore.audit_run_id == audit_run_id,
                PromptVisibilityScore.prompt_id == prompt_id,
                PromptVisibilityScore.engine_id == engine_id,
            )
        )
        if score is None:
            score = PromptVisibilityScore(
                audit_run_id=audit_run_id,
                prompt_id=prompt_id,
                engine_id=engine_id,
                locale_id=locale_id,
            )
            db.add(score)
        top_citation = citations[0] if citations else None
        score.locale_id = locale_id
        score.run_count = len(runs)
        score.mention_rate = _to_decimal(mention_rate * 100.0)
        score.citation_rate = _to_decimal(citation_rate * 100.0)
        score.average_citation_position = None if average_citation_position is None else _to_decimal(average_citation_position)
        score.visibility_score = _to_decimal(min(visibility_score, 100.0))
        score.top_cited_domain = None if top_citation is None else top_citation.domain
        score.top_cited_url = None if top_citation is None else top_citation.url
        score.diagnostics_json = {"run_ids": [str(item.id) for item in runs]}

    engine_grouped: dict[uuid.UUID, list[PromptVisibilityScore]] = {}
    for item in list(
        db.scalars(select(PromptVisibilityScore).where(PromptVisibilityScore.audit_run_id == audit_run_id))
    ):
        engine_grouped.setdefault(item.engine_id, []).append(item)

    for engine_id, items in engine_grouped.items():
        mention_rate = sum(float(item.mention_rate) for item in items) / len(items)
        citation_rate = sum(float(item.citation_rate) for item in items) / len(items)
        visibility_score = sum(float(item.visibility_score) for item in items) / len(items)
        top_domains = Counter(item.top_cited_domain for item in items if item.top_cited_domain)
        record = db.scalar(
            select(EngineVisibilityScore).where(
                EngineVisibilityScore.audit_run_id == audit_run_id,
                EngineVisibilityScore.engine_id == engine_id,
            )
        )
        if record is None:
            record = EngineVisibilityScore(audit_run_id=audit_run_id, engine_id=engine_id)
            db.add(record)
        record.prompt_count = len(items)
        record.mention_rate = _to_decimal(mention_rate)
        record.citation_rate = _to_decimal(citation_rate)
        record.visibility_score = _to_decimal(visibility_score)
        record.share_of_voice_json = dict(top_domains)
        record.diagnostics_json = {"top_domain_count": len(top_domains)}

    db.commit()
