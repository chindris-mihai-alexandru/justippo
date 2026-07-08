# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from datetime import date, datetime

from contribution_analytics.sprints import (
    UNASSIGNED,
    resolve_sprint,
    sprint_from_labels,
    sprint_from_timestamp,
)

WINDOWS = [
    ("Sprint 1", date(2026, 5, 5), date(2026, 6, 1)),
    ("Sprint 2", date(2026, 6, 2), date(2026, 6, 28)),
    ("Sprint 3", date(2026, 6, 29), date(2026, 7, 12)),
]
NAMES = [w[0] for w in WINDOWS]


def test_label_variants_match():
    assert sprint_from_labels(["sprint-2"], NAMES) == "Sprint 2"
    assert sprint_from_labels(["Sprint 3"], NAMES) == "Sprint 3"
    assert sprint_from_labels(["milestone: sprint 1"], NAMES) == "Sprint 1"
    assert sprint_from_labels(["s2"], NAMES) == "Sprint 2"
    assert sprint_from_labels(["bug", "backend"], NAMES) is None


def test_timestamp_windows():
    assert sprint_from_timestamp(datetime(2026, 5, 10), WINDOWS) == "Sprint 1"
    assert sprint_from_timestamp(datetime(2026, 6, 15), WINDOWS) == "Sprint 2"
    assert sprint_from_timestamp(datetime(2026, 7, 1), WINDOWS) == "Sprint 3"
    assert sprint_from_timestamp(datetime(2026, 1, 1), WINDOWS) is None
    assert sprint_from_timestamp(None, WINDOWS) is None


def test_resolve_prefers_label_over_timestamp():
    # Timestamp is in Sprint 1 window, but the label says Sprint 3.
    ts = datetime(2026, 5, 20)
    assert resolve_sprint(["sprint-3"], ts, WINDOWS) == "Sprint 3"


def test_resolve_falls_back_to_unassigned():
    assert resolve_sprint([], datetime(2020, 1, 1), WINDOWS) == UNASSIGNED
    assert resolve_sprint([], None, WINDOWS) == UNASSIGNED
