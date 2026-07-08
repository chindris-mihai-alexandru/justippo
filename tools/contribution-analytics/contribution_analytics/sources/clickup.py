# SPDX-License-Identifier: AGPL-3.0-or-later
"""ClickUp (legacy) data source — evidence-based.

Parses a ClickUp CSV export into contribution items. As with GitHub and Notion,
the ClickUp assignee is treated as *metadata only*. Credit is awarded from:

* an optional ``Actual Contributors`` column (manual mini-syntax), or
* a global manual-overrides file keyed by task title.

Tasks without any evidence are flagged for manual review rather than scored on
assignment. Only CSV is supported (self-contained via the ``csv`` stdlib module);
this is a legacy/optional source per the SRS.
"""

from __future__ import annotations

import csv
import io
import re
from collections.abc import Iterable
from datetime import datetime

from ..classifier import classify
from ..config import Settings, canonical_member, is_bot
from ..evidence import (
    lookup_manual_override,
    manual_to_evidence,
    parse_manual_contributors,
)
from ..models import ContributionItem
from ..sprints import resolve_sprint

_DONE_STATES = {"done", "complete", "completed", "closed", "resolved", "shipped"}
_IN_PROGRESS_STATES = {"in progress", "in-progress", "doing", "started", "review", "active"}

_COLUMN_ALIASES = {
    "name": ["task name", "name", "task", "title"],
    "status": ["status", "task status"],
    "assignees": ["assignees", "assignee", "owner", "assigned to"],
    "tags": ["tags", "labels"],
    "sprint": ["sprint", "list name", "list", "milestone", "folder name"],
    "created": ["date created", "created", "start date"],
    "closed": ["date closed", "date done", "date completed", "completed date"],
    "contributors": ["actual contributors", "actual_contributors", "contributors"],
}


def _build_header_index(fieldnames: Iterable[str]) -> dict[str, str]:
    lowered = {name.strip().lower(): name for name in fieldnames if name}
    resolved: dict[str, str] = {}
    for canonical, aliases in _COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lowered:
                resolved[canonical] = lowered[alias]
                break
    return resolved


def _split_people(value: str) -> list[str]:
    if not value:
        return []
    return [p.strip() for p in re.split(r"[;,]", value) if p.strip()]


def _parse_ts(value: str) -> datetime | None:
    value = (value or "").strip()
    if not value:
        return None
    for fmt in (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d",
        "%m/%d/%Y %H:%M:%S",
        "%m/%d/%Y",
        "%d/%m/%Y",
    ):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def item_from_clickup_row(
    row: dict[str, str], index: dict[str, str], settings: Settings
) -> ContributionItem | None:
    def get(field: str) -> str:
        col = index.get(field)
        return (row.get(col, "") if col else "") or ""

    status_l = get("status").strip().lower()
    is_done = status_l in _DONE_STATES
    is_in_progress = (not is_done) and status_l in _IN_PROGRESS_STATES
    if not (is_done or is_in_progress):
        return None

    title = get("name") or "clickup task"
    tags = _split_people(get("tags"))
    ts = _parse_ts(get("closed")) or _parse_ts(get("created"))
    sprint_hints = list(tags)
    if get("sprint"):
        sprint_hints.append(get("sprint"))
    assignees = [
        canonical_member(a, settings.member_aliases)
        for a in _split_people(get("assignees"))
        if a and not is_bot(a)
    ]

    item = ContributionItem(
        source="clickup",
        kind="clickup_task",
        identifier=f"clickup:{title}",
        title=title,
        url="",
        state="done" if is_done else "in_progress",
        sprint=resolve_sprint(sprint_hints, ts, settings.sprints),
        work_type=classify(title, tags),
        labels=tags,
        assignees=assignees,
    )

    manual_text = get("contributors")
    manual = parse_manual_contributors(manual_text, settings.member_aliases) if manual_text else None
    if not manual:
        manual = lookup_manual_override([item.identifier, title], settings.manual_overrides)
    if manual:
        item.evidence = manual_to_evidence(manual, settings.scoring, item.url)
        item.manual_override = True

    return item


def import_clickup_items_from_text(text: str, settings: Settings) -> list[ContributionItem]:
    """Parse a ClickUp CSV string into items (pure, testable)."""

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return []
    index = _build_header_index(reader.fieldnames)
    if "name" not in index or "status" not in index:
        return []
    items: list[ContributionItem] = []
    for row in reader:
        item = item_from_clickup_row(row, index, settings)
        if item is not None:
            items.append(item)
    return items


def import_clickup_items(
    settings: Settings, path: str | None = None
) -> list[ContributionItem]:
    """Load and parse a ClickUp CSV export from disk (optional source)."""

    export_path = path or settings.clickup_export_path
    if not export_path:
        return []
    try:
        with open(export_path, encoding="utf-8-sig") as fh:
            text = fh.read()
    except OSError:
        return []
    return import_clickup_items_from_text(text, settings)
