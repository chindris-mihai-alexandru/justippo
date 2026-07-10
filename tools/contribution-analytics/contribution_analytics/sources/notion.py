# SPDX-License-Identifier: AGPL-3.0-or-later
"""Notion data source — evidence-based.

The Notion sprint board is used for *planning visibility*: the task owner is
carried as assignment metadata, never as automatic contribution credit. Actual
credit comes from evidence attached to the task:

* a linked GitHub PR (resolved against the GitHub PR index → real PR evidence),
* a manually verified ``Actual Contributors`` field, and
* Figma/Stitch design links (recorded; require a manual mapping to earn points).

Tasks with an owner but no evidence are flagged for manual review rather than
being scored on assignment alone.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any

from ..classifier import classify
from ..config import Settings, canonical_member, is_bot, is_ignorable_assignee
from ..evidence import (
    find_figma_links,
    lookup_manual_override,
    manual_to_evidence,
    parse_manual_contributors,
    parse_pr_links,
)
from ..models import (
    ContributionItem,
    ContributorEvidence,
    CreditRole,
    EvidenceSource,
)
from ..sprints import resolve_sprint

NOTION_API = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"

_DONE_STATES = {"done", "complete", "completed", "closed", "shipped"}
_IN_PROGRESS_STATES = {"in progress", "in-progress", "doing", "started", "review"}
_CONTRIBUTOR_KEYS = ("actual contributors", "actual_contributors", "contributors", "evidence contributors")


def _plain_title(prop: dict) -> str:
    return "".join(t.get("plain_text", "") for t in prop.get("title", []) if isinstance(t, dict))


def _rich_text(prop: dict) -> str:
    return "".join(t.get("plain_text", "") for t in prop.get("rich_text", []) if isinstance(t, dict))


def _multi_select_names(prop: dict) -> list[str]:
    return [t.get("name", "") for t in prop.get("multi_select", []) if t.get("name")]


def _people_names(prop: dict) -> list[str]:
    return [p.get("name", "") for p in prop.get("people", []) if p.get("name")]


def _select_name(prop: dict) -> str:
    sel = prop.get("select")
    return sel.get("name", "") if isinstance(sel, dict) and sel else ""


def _status_name(prop: dict) -> str:
    status = prop.get("status")
    if isinstance(status, dict) and status:
        return status.get("name", "")
    return _select_name(prop)


def _parse_ts(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _extract_owners(props: dict[str, Any]) -> list[str]:
    for key in ("Assignees", "Assignee", "Owner", "Person"):
        if key in props:
            prop = props[key]
            names = _multi_select_names(prop) or _people_names(prop)
            if _select_name(prop):
                names.append(_select_name(prop))
            names = [n for n in names if n]
            if names:
                return names
    return []


def _extract_sprint_hints(props: dict[str, Any]) -> list[str]:
    hints: list[str] = []
    for key in ("Sprint", "Milestone", "Iteration"):
        if key in props:
            prop = props[key]
            hints.extend(_multi_select_names(prop))
            if _select_name(prop):
                hints.append(_select_name(prop))
            if _status_name(prop):
                hints.append(_status_name(prop))
    for key in ("Tags", "Labels"):
        if key in props:
            hints.extend(_multi_select_names(props[key]))
    return [h for h in hints if h]


def _collect_text_and_urls(props: dict[str, Any]) -> str:
    """Gather all plain text + URLs across a page's properties."""
    blob: list[str] = []
    for prop in props.values():
        if not isinstance(prop, dict):
            continue
        if prop.get("url"):
            blob.append(str(prop["url"]))
        blob.append(_rich_text(prop))
        blob.append(_plain_title(prop))
    return "\n".join(b for b in blob if b)


def _extract_manual_field(props: dict[str, Any]) -> str:
    for key, prop in props.items():
        if key.strip().lower() in _CONTRIBUTOR_KEYS and isinstance(prop, dict):
            text = _rich_text(prop)
            if not text:
                names = _multi_select_names(prop) or _people_names(prop)
                text = "; ".join(names)
            if text:
                return text
    return ""


def events_from_notion_page(
    page: dict,
    settings: Settings,
    pr_index: dict[int, Any] | None = None,
) -> ContributionItem | None:
    """Convert one Notion page (task) into an evidence-based item.

    Returns ``None`` for tasks that are neither done nor in progress.
    """

    from .github import pr_evidence  # local import avoids a cycle

    pr_index = pr_index or {}
    props = page.get("properties", {}) or {}
    title_prop = props.get("Name") or props.get("Title") or props.get("Task") or {}
    title = _plain_title(title_prop) or page.get("id", "notion task")

    status = _status_name(props.get("Task Status", {})) or _status_name(props.get("Status", {}))
    status_l = status.strip().lower()
    completed_checkbox = props.get("Completed", {}).get("checkbox", False)
    is_done = completed_checkbox or status_l in _DONE_STATES
    is_in_progress = (not is_done) and status_l in _IN_PROGRESS_STATES
    if not (is_done or is_in_progress):
        return None

    tags: list[str] = []
    for key in ("Tags", "Labels"):
        if key in props:
            tags.extend(_multi_select_names(props[key]))

    ts = _parse_ts(page.get("last_edited_time")) or _parse_ts(page.get("created_time"))
    sprint = resolve_sprint(_extract_sprint_hints(props), ts, settings.sprints)
    owners = [
        canonical_member(o, settings.member_aliases)
        for o in _extract_owners(props)
        if o and not is_bot(o) and not is_ignorable_assignee(o)
    ]

    text_blob = _collect_text_and_urls(props)
    pr_links = parse_pr_links(text_blob)
    figma_links = find_figma_links(text_blob)

    item = ContributionItem(
        source="notion",
        kind="notion_task",
        identifier=page.get("id", title),
        title=title,
        url=page.get("url", "") or page.get("id", ""),
        state="done" if is_done else "in_progress",
        sprint=sprint,
        work_type=classify(title, tags),
        labels=tags,
        assignees=owners,
        linked_prs=[f"PR#{n}" for n in sorted(pr_links)],
    )

    # 1) Manual override (page field or global overrides file) takes precedence.
    manual_text = _extract_manual_field(props)
    manual = parse_manual_contributors(manual_text, settings.member_aliases) if manual_text else None
    if not manual:
        manual = lookup_manual_override([item.identifier, title], settings.manual_overrides)
    if manual:
        item.evidence = manual_to_evidence(manual, settings.scoring, item.url)
        item.manual_override = True
        return item

    # 2) Linked GitHub PRs → real PR evidence.
    for num in sorted(pr_links):
        pr = pr_index.get(num)
        if pr is not None:
            item.evidence.extend(pr_evidence(pr, settings))

    # 3) Figma/Stitch links: recorded as metadata. Design artifacts have no
    #    attributable author, so they need a manual mapping to earn points and
    #    otherwise leave the task flagged for manual review.
    if figma_links:
        item.labels = list(item.labels) + [f"design-links:{len(figma_links)}"]

    # 4) Optional owner credit — only when explicitly enabled (default 0 = metadata).
    if settings.scoring.notion_owner > 0:
        for who in owners:
            item.evidence.append(
                ContributorEvidence(
                    member=who,
                    role=CreditRole.PLANNING,
                    source=EvidenceSource.NOTION_OWNER,
                    detail="task owner",
                    reference=item.url,
                    points=settings.scoring.notion_owner,
                    raw_actor=who,
                )
            )

    return item


def _default_fetch(settings: Settings) -> list[dict]:  # pragma: no cover - network path
    from ._http import request_json

    headers = {
        "Authorization": f"Bearer {settings.notion_token}",
        "Notion-Version": NOTION_VERSION,
    }
    results: list[dict] = []
    cursor: str | None = None
    while True:
        body: dict[str, Any] = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        status, data, _ = request_json(
            "POST",
            f"{NOTION_API}/databases/{settings.notion_database_id}/query",
            headers=headers,
            body=body,
        )
        if status != 200 or not isinstance(data, dict):
            break
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        cursor = data.get("next_cursor")
    return results


def import_notion_items(
    settings: Settings,
    pr_index: dict[int, Any] | None = None,
    fetch_fn: Callable[[Settings], list[dict]] | None = None,
) -> list[ContributionItem]:
    """Fetch Notion tasks and normalise them into evidence-based items."""

    if fetch_fn is None:
        if not settings.notion_token or not settings.notion_database_id:
            return []
        fetch_fn = _default_fetch

    items: list[ContributionItem] = []
    for page in fetch_fn(settings):
        item = events_from_notion_page(page, settings, pr_index)
        if item is not None:
            items.append(item)
    return items
