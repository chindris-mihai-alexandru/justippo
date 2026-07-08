# SPDX-License-Identifier: AGPL-3.0-or-later
"""Map contributions to sprints.

Two strategies, applied in priority order:
1. Explicit sprint/milestone labels on the item (e.g. "sprint 2", "milestone: sprint-3").
2. The item's timestamp against the configured sprint date windows.

Falls back to ``"unassigned"`` when neither yields a match.
"""

from __future__ import annotations

import re
from datetime import date, datetime

UNASSIGNED = "unassigned"

_SPRINT_LABEL_RE = re.compile(r"sprint[\s\-_:]*([0-9]+)", re.IGNORECASE)


def sprint_from_labels(labels: list[str], known_sprints: list[str]) -> str | None:
    """Extract a sprint from labels/tags/milestone strings.

    Matches free-form variants like ``sprint-2``, ``Sprint 2``, ``s2`` when a
    matching canonical sprint name exists.
    """

    canonical_by_num = {}
    for name in known_sprints:
        m = _SPRINT_LABEL_RE.search(name)
        if m:
            canonical_by_num[m.group(1)] = name

    for label in labels:
        if not label:
            continue
        m = _SPRINT_LABEL_RE.search(label)
        if m and m.group(1) in canonical_by_num:
            return canonical_by_num[m.group(1)]
        # Compact "s2" style.
        compact = re.fullmatch(r"s([0-9]+)", label.strip(), re.IGNORECASE)
        if compact and compact.group(1) in canonical_by_num:
            return canonical_by_num[compact.group(1)]
    return None


def sprint_from_timestamp(
    ts: datetime | None, windows: list[tuple[str, date, date]]
) -> str | None:
    """Map a timestamp onto sprint date windows (inclusive of both ends)."""

    if ts is None:
        return None
    d = ts.date()
    for name, start, end in windows:
        if start <= d <= end:
            return name
    return None


def resolve_sprint(
    labels: list[str],
    ts: datetime | None,
    windows: list[tuple[str, date, date]],
) -> str:
    """Resolve the best sprint for an item, preferring explicit labels."""

    known = [w[0] for w in windows]
    from_label = sprint_from_labels(labels, known)
    if from_label:
        return from_label
    from_ts = sprint_from_timestamp(ts, windows)
    if from_ts:
        return from_ts
    return UNASSIGNED
