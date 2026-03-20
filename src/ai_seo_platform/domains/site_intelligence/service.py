from __future__ import annotations

import hashlib
import re
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urljoin, urlsplit, urlunsplit

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ai_seo_platform.core.settings import get_settings
from ai_seo_platform.domains.audit_engine.service import (
    advance_audit_stage,
    create_run_warning,
    enqueue_job_execution,
    get_audit,
    mark_job_execution_failed,
    mark_job_execution_started,
    mark_job_execution_succeeded,
)
from ai_seo_platform.domains.project_control.models import AuditProfile, TrackedDomain
from ai_seo_platform.domains.site_intelligence.models import (
    CrawlTarget,
    DiscoveredUrl,
    PageFetchAttempt,
    PageSnapshot,
    RenderArtifact,
    RobotsTxtSnapshot,
    SitemapArtifact,
)
from ai_seo_platform.storage.s3 import write_json_artifact, write_text_artifact


DISCOVERY_TARGET_TYPES = {"robots_txt", "sitemap"}
TERMINAL_TARGET_STATUSES = {"completed", "failed", "skipped", "cancelled"}


@dataclass(frozen=True)
class DiscoveryPlanResult:
    audit_run_id: uuid.UUID
    created_target_ids: list[uuid.UUID]
    queued_job_ids: list[uuid.UUID]


@dataclass(frozen=True)
class CrawlExecutionResult:
    audit_run_id: uuid.UUID
    crawl_target_id: uuid.UUID
    target_type: str
    status: str
    created_target_ids: list[uuid.UUID]
    queued_job_ids: list[uuid.UUID]


def normalize_url(url: str) -> str:
    parsed = urlsplit(url.strip())
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"
    if path != "/" and path.endswith("/"):
        path = path[:-1]
    return urlunsplit((scheme, netloc, path, parsed.query, ""))


def url_hash(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode("utf-8")).hexdigest()


def build_domain_base_url(host: str, scheme: str = "https") -> str:
    normalized_host = host.strip().lower().strip("/")
    normalized_scheme = scheme.strip().lower()
    return f"{normalized_scheme}://{normalized_host}"


def build_artifact_uri(audit_run_id: uuid.UUID, category: str, identifier: str, extension: str) -> str:
    settings = get_settings()
    safe_category = category.strip().replace(" ", "-")
    safe_identifier = identifier.strip().replace("/", "_")
    safe_extension = extension.lstrip(".")
    return f"s3://{settings.s3_bucket}/audits/{audit_run_id}/{safe_category}/{safe_identifier}.{safe_extension}"


def _safe_int(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_robots_txt(body: str) -> dict[str, Any]:
    sitemaps: list[str] = []
    current_agents: list[str] = []
    crawl_delay_by_agent: dict[str, str] = {}
    allow_count = 0
    disallow_count = 0

    for raw_line in body.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue

        key, value = line.split(":", 1)
        normalized_key = key.strip().lower()
        normalized_value = value.strip()
        if not normalized_value:
            continue

        if normalized_key == "user-agent":
            current_agents = [normalized_value]
        elif normalized_key == "crawl-delay":
            for agent in current_agents or ["*"]:
                crawl_delay_by_agent[agent] = normalized_value
        elif normalized_key == "sitemap":
            sitemaps.append(normalized_value)
        elif normalized_key == "allow":
            allow_count += 1
        elif normalized_key == "disallow":
            disallow_count += 1

    return {
        "sitemaps": sorted(set(sitemaps)),
        "crawl_delay_by_agent": crawl_delay_by_agent,
        "allow_count": allow_count,
        "disallow_count": disallow_count,
    }


def parse_sitemap_xml(body: str) -> dict[str, Any]:
    soup = BeautifulSoup(body, "xml")
    sitemap_nodes = soup.find_all("sitemap")
    url_nodes = soup.find_all("url")

    nested_sitemaps = [
        node.loc.get_text(strip=True)
        for node in sitemap_nodes
        if node.loc and node.loc.get_text(strip=True)
    ]
    page_urls = [
        node.loc.get_text(strip=True)
        for node in url_nodes
        if node.loc and node.loc.get_text(strip=True)
    ]

    if soup.find("sitemapindex") is not None:
        sitemap_type = "sitemap_index"
    elif soup.find("urlset") is not None:
        sitemap_type = "urlset"
    else:
        sitemap_type = "unknown"

    return {
        "sitemap_type": sitemap_type,
        "nested_sitemaps": nested_sitemaps,
        "page_urls": page_urls,
    }


def extract_internal_links(html: str, base_url: str, host: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    links: list[str] = []
    for anchor in soup.find_all("a", href=True):
        candidate = normalize_url(urljoin(base_url, anchor["href"]))
        parsed = urlsplit(candidate)
        if parsed.netloc.lower() != host.lower():
            continue
        if parsed.scheme not in {"http", "https"}:
            continue
        links.append(candidate)
    return list(dict.fromkeys(links))


def _extract_schema_types(soup: BeautifulSoup | None) -> list[str]:
    if soup is None:
        return []
    schema_types: list[str] = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        lowered = script.get_text(" ", strip=True).lower()
        for marker in ("faqpage", "organization", "product", "article", "webpage", "localbusiness"):
            if marker in lowered:
                schema_types.append(marker)
    return sorted(set(schema_types))


def list_robots_snapshots(db: Session, audit_run_id: uuid.UUID) -> list[RobotsTxtSnapshot]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(RobotsTxtSnapshot)
            .where(RobotsTxtSnapshot.audit_run_id == audit_run_id)
            .order_by(RobotsTxtSnapshot.created_at.asc())
        )
    )


def list_sitemap_artifacts(db: Session, audit_run_id: uuid.UUID) -> list[SitemapArtifact]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(SitemapArtifact)
            .where(SitemapArtifact.audit_run_id == audit_run_id)
            .order_by(SitemapArtifact.created_at.asc())
        )
    )


def list_discovered_urls(db: Session, audit_run_id: uuid.UUID) -> list[DiscoveredUrl]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(DiscoveredUrl)
            .where(DiscoveredUrl.audit_run_id == audit_run_id)
            .order_by(DiscoveredUrl.priority_score.asc(), DiscoveredUrl.created_at.asc())
        )
    )


def list_crawl_targets(db: Session, audit_run_id: uuid.UUID) -> list[CrawlTarget]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(CrawlTarget)
            .where(CrawlTarget.audit_run_id == audit_run_id)
            .order_by(CrawlTarget.priority_score.asc(), CrawlTarget.created_at.asc())
        )
    )


def list_page_snapshots(db: Session, audit_run_id: uuid.UUID) -> list[PageSnapshot]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PageSnapshot)
            .where(PageSnapshot.audit_run_id == audit_run_id)
            .order_by(PageSnapshot.created_at.asc())
        )
    )


def list_render_artifacts(db: Session, audit_run_id: uuid.UUID) -> list[RenderArtifact]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(RenderArtifact)
            .where(RenderArtifact.audit_run_id == audit_run_id)
            .order_by(RenderArtifact.created_at.asc())
        )
    )


def list_page_fetch_attempts(db: Session, audit_run_id: uuid.UUID) -> list[PageFetchAttempt]:
    get_audit(db, audit_run_id)
    return list(
        db.scalars(
            select(PageFetchAttempt)
            .where(PageFetchAttempt.audit_run_id == audit_run_id)
            .order_by(PageFetchAttempt.created_at.asc())
        )
    )


def _get_audit_profile(db: Session, audit_profile_id: uuid.UUID) -> AuditProfile:
    profile = db.get(AuditProfile, audit_profile_id)
    if profile is None:
        raise ValueError(f"AuditProfile {audit_profile_id} not found")
    return profile


def _get_tracked_domains_for_audit(db: Session, audit_run_id: uuid.UUID) -> list[TrackedDomain]:
    run = get_audit(db, audit_run_id)
    frozen = run.frozen_config_json or {}
    tracked_ids = [uuid.UUID(item) for item in frozen.get("tracked_domain_ids", [])]
    if tracked_ids:
        return list(
            db.scalars(
                select(TrackedDomain)
                .where(TrackedDomain.id.in_(tracked_ids))
                .order_by(TrackedDomain.is_primary.desc(), TrackedDomain.created_at.asc())
            )
        )
    return list(
        db.scalars(
            select(TrackedDomain)
            .where(TrackedDomain.project_id == run.project_id, TrackedDomain.status == "active")
            .order_by(TrackedDomain.is_primary.desc(), TrackedDomain.created_at.asc())
        )
    )


def _stage_for_target_type(target_type: str) -> str:
    return "discovering" if target_type in DISCOVERY_TARGET_TYPES else "crawling"


def _get_stage_checkpoint(db: Session, audit_run_id: uuid.UUID, stage: str):
    from ai_seo_platform.domains.audit_engine.models import AuditStageCheckpoint

    return db.scalar(
        select(AuditStageCheckpoint).where(
            AuditStageCheckpoint.audit_run_id == audit_run_id,
            AuditStageCheckpoint.stage == stage,
        )
    )


def _bump_expected_jobs(db: Session, audit_run_id: uuid.UUID, stage: str, amount: int) -> None:
    if amount <= 0:
        return
    checkpoint = _get_stage_checkpoint(db, audit_run_id, stage)
    if checkpoint is None:
        return
    checkpoint.expected_job_count += amount
    db.add(checkpoint)
    db.flush()


def _bump_completed_jobs(db: Session, audit_run_id: uuid.UUID, stage: str, success: bool) -> None:
    checkpoint = _get_stage_checkpoint(db, audit_run_id, stage)
    if checkpoint is None:
        return
    if success:
        checkpoint.completed_job_count += 1
    else:
        checkpoint.failed_job_count += 1
        checkpoint.warning_count += 1
    db.add(checkpoint)
    db.flush()


def _get_or_create_discovered_url(
    db: Session,
    *,
    audit_run_id: uuid.UUID,
    tracked_domain_id: uuid.UUID | None,
    source_type: str,
    source_reference: str | None,
    url: str,
    depth: int,
    priority_score: int,
    discovery_reason: str,
) -> DiscoveredUrl:
    normalized = normalize_url(url)
    normalized_hash = url_hash(normalized)
    existing = db.scalar(
        select(DiscoveredUrl).where(
            DiscoveredUrl.audit_run_id == audit_run_id,
            DiscoveredUrl.normalized_url_hash == normalized_hash,
        )
    )
    if existing is not None:
        return existing

    discovered = DiscoveredUrl(
        audit_run_id=audit_run_id,
        tracked_domain_id=tracked_domain_id,
        source_type=source_type,
        source_reference=source_reference,
        url=normalized,
        normalized_url_hash=normalized_hash,
        depth=depth,
        priority_score=priority_score,
        discovery_reason=discovery_reason,
        status="candidate",
    )
    db.add(discovered)
    db.flush()
    return discovered


def _get_or_create_crawl_target(
    db: Session,
    *,
    audit_run_id: uuid.UUID,
    discovered_url_id: uuid.UUID | None,
    tracked_domain_id: uuid.UUID | None,
    target_type: str,
    url: str,
    depth: int,
    priority_score: int,
    fetch_strategy: str,
    metadata_json: dict | None = None,
) -> tuple[CrawlTarget, bool]:
    normalized = normalize_url(url)
    normalized_hash = url_hash(normalized)
    existing = db.scalar(
        select(CrawlTarget).where(
            CrawlTarget.audit_run_id == audit_run_id,
            CrawlTarget.target_type == target_type,
            CrawlTarget.normalized_url_hash == normalized_hash,
        )
    )
    if existing is not None:
        return existing, False

    target = CrawlTarget(
        audit_run_id=audit_run_id,
        discovered_url_id=discovered_url_id,
        tracked_domain_id=tracked_domain_id,
        target_type=target_type,
        url=normalized,
        normalized_url_hash=normalized_hash,
        depth=depth,
        priority_score=priority_score,
        fetch_strategy=fetch_strategy,
        metadata_json=metadata_json,
        status="queued",
        scheduled_at=datetime.now(UTC),
    )
    db.add(target)
    db.flush()
    return target, True


def _queue_crawl_job(db: Session, target: CrawlTarget) -> uuid.UUID:
    job = enqueue_job_execution(
        db,
        audit_run_id=target.audit_run_id,
        queue_name="crawl",
        job_type="site_intelligence.execute_crawl_target",
        target_entity_type="crawl_target",
        target_entity_id=target.id,
        idempotency_key=f"crawl.execute:{target.id}",
        diagnostics_json={"target_type": target.target_type, "url": target.url},
    )
    _bump_expected_jobs(db, target.audit_run_id, _stage_for_target_type(target.target_type), 1)
    return job.id


def _find_job_for_target(db: Session, crawl_target_id: uuid.UUID):
    from ai_seo_platform.domains.audit_engine.models import JobExecution

    return db.scalar(
        select(JobExecution)
        .where(
            JobExecution.target_entity_type == "crawl_target",
            JobExecution.target_entity_id == crawl_target_id,
            JobExecution.status.in_(("queued", "running")),
        )
        .order_by(JobExecution.created_at.desc())
    )


def _remaining_page_budget(db: Session, audit_run_id: uuid.UUID, max_pages: int) -> int:
    current_count = db.scalar(
        select(func.count()).select_from(CrawlTarget).where(
            CrawlTarget.audit_run_id == audit_run_id,
            CrawlTarget.target_type == "page",
        )
    )
    return max(max_pages - int(current_count or 0), 0)


def _sync_audit_progress(db: Session, audit_run_id: uuid.UUID) -> None:
    run = get_audit(db, audit_run_id)

    outstanding_discovery = int(
        db.scalar(
            select(func.count()).select_from(CrawlTarget).where(
                CrawlTarget.audit_run_id == audit_run_id,
                CrawlTarget.target_type.in_(tuple(DISCOVERY_TARGET_TYPES)),
                CrawlTarget.status.not_in(tuple(TERMINAL_TARGET_STATUSES)),
            )
        )
        or 0
    )
    outstanding_pages = int(
        db.scalar(
            select(func.count()).select_from(CrawlTarget).where(
                CrawlTarget.audit_run_id == audit_run_id,
                CrawlTarget.target_type == "page",
                CrawlTarget.status.not_in(tuple(TERMINAL_TARGET_STATUSES)),
            )
        )
        or 0
    )

    if run.status == "discovering" and outstanding_discovery == 0:
        if outstanding_pages > 0:
            advance_audit_stage(
                db,
                audit_id=audit_run_id,
                from_stage="discovering",
                to_stage="crawling",
                run_status="crawling",
                message="Discovery completed and crawl targets are in progress.",
            )
        else:
            advance_audit_stage(
                db,
                audit_id=audit_run_id,
                from_stage="discovering",
                to_stage="rendering",
                run_status="rendering",
                message="Discovery completed and no page crawl targets remain.",
            )
    elif run.status == "crawling" and outstanding_pages == 0:
        advance_audit_stage(
            db,
            audit_id=audit_run_id,
            from_stage="crawling",
            to_stage="rendering",
            run_status="rendering",
            message="Crawl targets completed and rendering may begin.",
        )


def _detect_js_required(snapshot: PageSnapshot, metadata: dict[str, Any]) -> bool:
    word_count = int(metadata.get("word_count", 0) or 0)
    heading_count = len(metadata.get("headers", []))
    return snapshot.is_html and word_count < 120 and heading_count == 0


def render_pages_for_audit(db: Session, audit_run_id: uuid.UUID) -> int:
    run = get_audit(db, audit_run_id)
    audit_profile = _get_audit_profile(db, run.audit_profile_id)
    snapshots = list(
        db.scalars(
            select(PageSnapshot)
            .where(PageSnapshot.audit_run_id == audit_run_id)
            .order_by(PageSnapshot.created_at.asc())
        )
    )

    processed = 0
    for snapshot in snapshots:
        metadata = snapshot.extracted_metadata_json or {}
        artifact = db.scalar(select(RenderArtifact).where(RenderArtifact.page_snapshot_id == snapshot.id))
        if artifact is None:
            artifact = RenderArtifact(
                audit_run_id=audit_run_id,
                page_snapshot_id=snapshot.id,
                tracked_domain_id=snapshot.tracked_domain_id,
            )
            db.add(artifact)

        js_required = _detect_js_required(snapshot, metadata)
        use_fallback = audit_profile.render_policy != "always"
        render_strategy = "playwright" if audit_profile.render_policy == "always" else "selective"

        artifact.render_strategy = render_strategy
        artifact.renderer_name = "playwright" if audit_profile.render_policy == "always" else "raw-fallback"
        artifact.js_required_detected = js_required
        artifact.used_fallback = use_fallback
        artifact.status = "completed" if snapshot.is_html else "skipped"
        artifact.rendered_html_artifact_uri = (
            build_artifact_uri(audit_run_id, "rendered-html", snapshot.normalized_url_hash, "html")
            if snapshot.is_html
            else None
        )
        artifact.screenshot_artifact_uri = (
            build_artifact_uri(audit_run_id, "screenshots", snapshot.normalized_url_hash, "png")
            if snapshot.is_html
            else None
        )
        artifact.content_parity_status = "parity_assumed" if snapshot.is_html else "not_applicable"
        artifact.content_parity_json = {
            "raw_word_count": metadata.get("word_count", 0),
            "rendered_word_count": metadata.get("word_count", 0),
            "mode": "simulated",
        }
        artifact.render_timing_ms = 0 if use_fallback else 250
        artifact.error_code = None
        artifact.error_message = None
        artifact.rendered_metadata_json = {
            "render_policy": audit_profile.render_policy,
            "js_required_detected": js_required,
            "source_snapshot_id": str(snapshot.id),
        }
        artifact.rendered_at = datetime.now(UTC)
        processed += 1

    db.commit()
    return processed


def plan_discovery(db: Session, audit_run_id: uuid.UUID) -> DiscoveryPlanResult:
    run = get_audit(db, audit_run_id)
    tracked_domains = _get_tracked_domains_for_audit(db, audit_run_id)

    created_target_ids: list[uuid.UUID] = []
    queued_job_ids: list[uuid.UUID] = []

    for domain in tracked_domains:
        base_url = build_domain_base_url(domain.host, domain.scheme)

        homepage = _get_or_create_discovered_url(
            db,
            audit_run_id=run.id,
            tracked_domain_id=domain.id,
            source_type="seed",
            source_reference="tracked_domain",
            url=f"{base_url}/",
            depth=0,
            priority_score=0,
            discovery_reason="homepage_seed",
        )
        page_target, page_created = _get_or_create_crawl_target(
            db,
            audit_run_id=run.id,
            discovered_url_id=homepage.id,
            tracked_domain_id=domain.id,
            target_type="page",
            url=homepage.url,
            depth=0,
            priority_score=0,
            fetch_strategy="raw",
            metadata_json={"seed_type": "homepage"},
        )
        if page_created:
            created_target_ids.append(page_target.id)
            queued_job_ids.append(_queue_crawl_job(db, page_target))

        robots_target, robots_created = _get_or_create_crawl_target(
            db,
            audit_run_id=run.id,
            discovered_url_id=None,
            tracked_domain_id=domain.id,
            target_type="robots_txt",
            url=urljoin(f"{base_url}/", "robots.txt"),
            depth=0,
            priority_score=-20,
            fetch_strategy="raw",
            metadata_json={"source_kind": "default"},
        )
        if robots_created:
            created_target_ids.append(robots_target.id)
            queued_job_ids.append(_queue_crawl_job(db, robots_target))

        sitemap_target, sitemap_created = _get_or_create_crawl_target(
            db,
            audit_run_id=run.id,
            discovered_url_id=None,
            tracked_domain_id=domain.id,
            target_type="sitemap",
            url=urljoin(f"{base_url}/", "sitemap.xml"),
            depth=0,
            priority_score=-10,
            fetch_strategy="raw",
            metadata_json={"source_kind": "default"},
        )
        if sitemap_created:
            created_target_ids.append(sitemap_target.id)
            queued_job_ids.append(_queue_crawl_job(db, sitemap_target))

    planning_checkpoint = _get_stage_checkpoint(db, run.id, "planning")
    if planning_checkpoint is not None:
        planning_checkpoint.checkpoint_payload_json = {
            "tracked_domain_count": len(tracked_domains),
            "created_target_count": len(created_target_ids),
            "queued_job_count": len(queued_job_ids),
        }
        planning_checkpoint.completed_job_count = len(queued_job_ids)
        db.add(planning_checkpoint)

    db.commit()
    return DiscoveryPlanResult(
        audit_run_id=run.id,
        created_target_ids=created_target_ids,
        queued_job_ids=queued_job_ids,
    )


def _persist_robots_snapshot(
    db: Session,
    *,
    target: CrawlTarget,
    response: httpx.Response,
    body: str,
    discovered_target_ids: list[uuid.UUID],
    discovered_job_ids: list[uuid.UUID],
) -> None:
    summary = parse_robots_txt(body)
    body_path = write_text_artifact(
        str(target.audit_run_id),
        "robots",
        f"{target.normalized_url_hash}.txt",
        body,
    )
    summary_path = write_json_artifact(
        str(target.audit_run_id),
        "robots",
        f"{target.normalized_url_hash}.summary.json",
        summary,
    )
    snapshot = RobotsTxtSnapshot(
        audit_run_id=target.audit_run_id,
        tracked_domain_id=target.tracked_domain_id,
        source_url=target.url,
        final_url=str(response.url),
        fetch_status="fetched",
        status_code=response.status_code,
        fetched_at=datetime.now(UTC),
        etag=response.headers.get("etag"),
        last_modified=response.headers.get("last-modified"),
        body_artifact_uri=body_path,
        parsed_summary_json={**summary, "summary_artifact_path": summary_path},
    )
    db.add(snapshot)
    db.flush()

    for sitemap_url in summary.get("sitemaps", []):
        crawl_target, created = _get_or_create_crawl_target(
            db,
            audit_run_id=target.audit_run_id,
            discovered_url_id=None,
            tracked_domain_id=target.tracked_domain_id,
            target_type="sitemap",
            url=sitemap_url,
            depth=0,
            priority_score=-15,
            fetch_strategy="raw",
            metadata_json={"source_kind": "robots"},
        )
        if created:
            discovered_target_ids.append(crawl_target.id)
            discovered_job_ids.append(_queue_crawl_job(db, crawl_target))


def _persist_sitemap_artifact(
    db: Session,
    *,
    target: CrawlTarget,
    response: httpx.Response,
    body: str,
    audit_profile: AuditProfile,
    discovered_target_ids: list[uuid.UUID],
    discovered_job_ids: list[uuid.UUID],
) -> None:
    parsed = parse_sitemap_xml(body)
    body_path = write_text_artifact(
        str(target.audit_run_id),
        "sitemaps",
        f"{target.normalized_url_hash}.xml",
        body,
    )
    summary_path = write_json_artifact(
        str(target.audit_run_id),
        "sitemaps",
        f"{target.normalized_url_hash}.summary.json",
        parsed,
    )
    sitemap_artifact = SitemapArtifact(
        audit_run_id=target.audit_run_id,
        tracked_domain_id=target.tracked_domain_id,
        source_kind=(target.metadata_json or {}).get("source_kind", "default"),
        source_url=target.url,
        final_url=str(response.url),
        fetch_status="fetched",
        status_code=response.status_code,
        sitemap_type=parsed["sitemap_type"],
        url_count=len(parsed["page_urls"]),
        nested_sitemap_count=len(parsed["nested_sitemaps"]),
        fetched_at=datetime.now(UTC),
        body_artifact_uri=body_path,
        parsed_summary_json={**parsed, "summary_artifact_path": summary_path},
    )
    db.add(sitemap_artifact)
    db.flush()

    for nested_sitemap in parsed["nested_sitemaps"]:
        crawl_target, created = _get_or_create_crawl_target(
            db,
            audit_run_id=target.audit_run_id,
            discovered_url_id=None,
            tracked_domain_id=target.tracked_domain_id,
            target_type="sitemap",
            url=nested_sitemap,
            depth=target.depth,
            priority_score=min(target.priority_score + 5, 50),
            fetch_strategy="raw",
            metadata_json={"source_kind": "sitemap_index"},
        )
        if created:
            discovered_target_ids.append(crawl_target.id)
            discovered_job_ids.append(_queue_crawl_job(db, crawl_target))

    remaining_budget = _remaining_page_budget(db, target.audit_run_id, audit_profile.max_pages)
    for page_url in parsed["page_urls"][:remaining_budget]:
        discovered = _get_or_create_discovered_url(
            db,
            audit_run_id=target.audit_run_id,
            tracked_domain_id=target.tracked_domain_id,
            source_type="sitemap",
            source_reference=target.url,
            url=page_url,
            depth=0,
            priority_score=10,
            discovery_reason="sitemap_url",
        )
        crawl_target, created = _get_or_create_crawl_target(
            db,
            audit_run_id=target.audit_run_id,
            discovered_url_id=discovered.id,
            tracked_domain_id=target.tracked_domain_id,
            target_type="page",
            url=discovered.url,
            depth=0,
            priority_score=10,
            fetch_strategy="raw",
            metadata_json={"source_kind": "sitemap"},
        )
        if created:
            discovered_target_ids.append(crawl_target.id)
            discovered_job_ids.append(_queue_crawl_job(db, crawl_target))


def _persist_page_snapshot(
    db: Session,
    *,
    target: CrawlTarget,
    response: httpx.Response,
    body: str,
    audit_profile: AuditProfile,
    discovered_target_ids: list[uuid.UUID],
    discovered_job_ids: list[uuid.UUID],
) -> None:
    content_type = response.headers.get("content-type")
    is_html = bool(content_type and "html" in content_type.lower())
    soup = BeautifulSoup(body, "lxml") if is_html else None

    title = soup.title.get_text(strip=True) if soup and soup.title else None
    meta_description = None
    canonical_url = None
    if soup:
        meta = soup.find("meta", attrs={"name": "description"})
        if meta is not None:
            meta_description = meta.get("content")
        canonical = soup.find("link", attrs={"rel": "canonical"})
        if canonical is not None:
            href = canonical.get("href")
            if href:
                canonical_url = normalize_url(urljoin(str(response.url), href))
    headings = [item.get_text(" ", strip=True) for item in soup.find_all(["h1", "h2", "h3"])] if soup else []
    h1_count = len(soup.find_all("h1")) if soup else 0
    internal_link_count = len(extract_internal_links(body, str(response.url), urlsplit(str(response.url)).netloc)) if soup else 0
    word_count = len(soup.get_text(" ", strip=True).split()) if soup else 0
    faq_count = len(soup.find_all(string=re.compile(r"\?$", re.MULTILINE))) if soup else 0
    list_count = len(soup.find_all(["ul", "ol"])) if soup else 0
    table_count = len(soup.find_all("table")) if soup else 0
    schema_types = _extract_schema_types(soup)
    html_path = write_text_artifact(
        str(target.audit_run_id),
        "html",
        f"{target.normalized_url_hash}.html",
        body,
    )
    text_path = (
        write_text_artifact(
            str(target.audit_run_id),
            "text",
            f"{target.normalized_url_hash}.txt",
            soup.get_text(" ", strip=True) if soup else "",
        )
        if is_html
        else None
    )

    snapshot = PageSnapshot(
        audit_run_id=target.audit_run_id,
        crawl_target_id=target.id,
        tracked_domain_id=target.tracked_domain_id,
        url=target.url,
        final_url=str(response.url),
        normalized_url_hash=target.normalized_url_hash,
        fetch_strategy=target.fetch_strategy,
        status_code=response.status_code,
        content_type=content_type,
        content_length_bytes=_safe_int(response.headers.get("content-length")),
        response_timing_ms=int(response.elapsed.total_seconds() * 1000),
        redirect_count=max(len(response.history), 0),
        canonical_url=canonical_url,
        title=title,
        meta_description=meta_description,
        is_html=is_html,
        html_artifact_uri=html_path,
        extracted_text_artifact_uri=text_path,
        extracted_metadata_json={
            "headers": headings,
            "h1_count": h1_count,
            "internal_link_count": internal_link_count,
            "word_count": word_count,
            "faq_count": faq_count,
            "list_count": list_count,
            "table_count": table_count,
            "schema_types": schema_types,
        },
        fetched_at=datetime.now(UTC),
    )
    db.add(snapshot)
    db.flush()

    if not is_html:
        return

    parsed_final_url = urlsplit(str(response.url))
    max_new_links = min(25, _remaining_page_budget(db, target.audit_run_id, audit_profile.max_pages))
    if target.depth >= audit_profile.crawl_depth or max_new_links <= 0:
        return

    for internal_link in extract_internal_links(body, str(response.url), parsed_final_url.netloc)[:max_new_links]:
        discovered = _get_or_create_discovered_url(
            db,
            audit_run_id=target.audit_run_id,
            tracked_domain_id=target.tracked_domain_id,
            source_type="crawl",
            source_reference=str(response.url),
            url=internal_link,
            depth=target.depth + 1,
            priority_score=min(target.priority_score + 15, 100),
            discovery_reason="internal_link",
        )
        crawl_target, created = _get_or_create_crawl_target(
            db,
            audit_run_id=target.audit_run_id,
            discovered_url_id=discovered.id,
            tracked_domain_id=target.tracked_domain_id,
            target_type="page",
            url=discovered.url,
            depth=discovered.depth,
            priority_score=discovered.priority_score,
            fetch_strategy="raw",
            metadata_json={"source_kind": "crawl"},
        )
        if created:
            discovered_target_ids.append(crawl_target.id)
            discovered_job_ids.append(_queue_crawl_job(db, crawl_target))


def execute_crawl_target(
    db: Session,
    *,
    audit_run_id: uuid.UUID,
    crawl_target_id: uuid.UUID,
    worker_id: str | None = None,
) -> CrawlExecutionResult:
    settings = get_settings()
    run = get_audit(db, audit_run_id)
    audit_profile = _get_audit_profile(db, run.audit_profile_id)
    target = db.get(CrawlTarget, crawl_target_id)
    if target is None or target.audit_run_id != run.id:
        raise ValueError(f"CrawlTarget {crawl_target_id} not found for audit {audit_run_id}")

    created_target_ids: list[uuid.UUID] = []
    queued_job_ids: list[uuid.UUID] = []
    job = _find_job_for_target(db, target.id)

    if target.status in TERMINAL_TARGET_STATUSES:
        return CrawlExecutionResult(
            audit_run_id=run.id,
            crawl_target_id=target.id,
            target_type=target.target_type,
            status=target.status,
            created_target_ids=created_target_ids,
            queued_job_ids=queued_job_ids,
        )

    target.status = "running"
    target.claimed_at = target.claimed_at or datetime.now(UTC)
    target.started_at = target.started_at or datetime.now(UTC)
    db.add(target)

    if job is not None:
        mark_job_execution_started(db, job, worker_id=worker_id)

    attempt_number = int(
        db.scalar(
            select(func.count()).select_from(PageFetchAttempt).where(PageFetchAttempt.crawl_target_id == target.id)
        )
        or 0
    ) + 1
    attempt = PageFetchAttempt(
        audit_run_id=run.id,
        crawl_target_id=target.id,
        attempt_number=attempt_number,
        requested_url=target.url,
        started_at=datetime.now(UTC),
    )
    db.add(attempt)
    db.flush()

    try:
        with httpx.Client(
            follow_redirects=True,
            timeout=settings.crawl_request_timeout_seconds,
            headers={"User-Agent": settings.crawl_user_agent},
        ) as client:
            response = client.get(target.url)

        body = response.text
        attempt.final_url = str(response.url)
        attempt.http_status = response.status_code
        attempt.response_headers_json = dict(response.headers)
        attempt.finished_at = datetime.now(UTC)
        target.last_http_status = response.status_code
        target.finished_at = datetime.now(UTC)
        target.status = "completed"
        target.last_error_code = None
        target.last_error_message = None

        if target.target_type == "robots_txt":
            _persist_robots_snapshot(
                db,
                target=target,
                response=response,
                body=body,
                discovered_target_ids=created_target_ids,
                discovered_job_ids=queued_job_ids,
            )
        elif target.target_type == "sitemap":
            _persist_sitemap_artifact(
                db,
                target=target,
                response=response,
                body=body,
                audit_profile=audit_profile,
                discovered_target_ids=created_target_ids,
                discovered_job_ids=queued_job_ids,
            )
        elif target.target_type == "page":
            _persist_page_snapshot(
                db,
                target=target,
                response=response,
                body=body,
                audit_profile=audit_profile,
                discovered_target_ids=created_target_ids,
                discovered_job_ids=queued_job_ids,
            )
        else:
            create_run_warning(
                db,
                audit_run_id=run.id,
                stage=_stage_for_target_type(target.target_type),
                severity="warning",
                code="unknown_target_type",
                message=f"Unsupported crawl target type {target.target_type}",
                entity_type="crawl_target",
                entity_id=target.id,
            )

        if job is not None:
            mark_job_execution_succeeded(
                db,
                job,
                diagnostics_json={
                    "target_type": target.target_type,
                    "url": target.url,
                    "created_target_count": len(created_target_ids),
                },
            )
        _bump_completed_jobs(db, run.id, _stage_for_target_type(target.target_type), success=True)
        db.commit()
        _sync_audit_progress(db, run.id)
    except httpx.HTTPError as exc:
        attempt.finished_at = datetime.now(UTC)
        attempt.network_error_code = exc.__class__.__name__
        attempt.network_error_message = str(exc)
        target.status = "failed"
        target.finished_at = datetime.now(UTC)
        target.last_error_code = exc.__class__.__name__
        target.last_error_message = str(exc)
        create_run_warning(
            db,
            audit_run_id=run.id,
            stage=_stage_for_target_type(target.target_type),
            severity="warning",
            code="crawl_request_failed",
            message=str(exc),
            entity_type="crawl_target",
            entity_id=target.id,
        )
        if job is not None:
            mark_job_execution_failed(
                db,
                job,
                error_code=exc.__class__.__name__,
                error_message=str(exc),
                diagnostics_json={"target_type": target.target_type, "url": target.url},
            )
        _bump_completed_jobs(db, run.id, _stage_for_target_type(target.target_type), success=False)
        db.commit()
        _sync_audit_progress(db, run.id)
    except Exception:
        db.rollback()
        raise

    return CrawlExecutionResult(
        audit_run_id=run.id,
        crawl_target_id=target.id,
        target_type=target.target_type,
        status=target.status,
        created_target_ids=created_target_ids,
        queued_job_ids=queued_job_ids,
    )
