# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from contribution_analytics.config import Settings
from contribution_analytics.sources.clickup import import_clickup_items_from_text

CSV = """Task Name,Status,Assignees,Tags,List Name,Date Created,Date Closed,Actual Contributors
Design architecture diagram,Complete,mihai,architecture,Sprint 1,2026-05-06,2026-05-15,Mihai: 100%, architecture
Write user docs,Complete,karen,documentation,Sprint 2,2026-06-03,2026-06-20,
Triage backlog,To Do,ahmed,planning,Sprint 1,2026-05-07,,
"""


def test_assignee_alone_needs_review(settings: Settings):
    items = import_clickup_items_from_text(CSV, settings)
    # To Do is ignored → 2 items.
    assert len(items) == 2
    docs = next(i for i in items if i.title == "Write user docs")
    assert docs.assignees == ["Karen Mariano"]  # metadata only
    assert docs.needs_manual_review() is True  # no evidence column filled
    assert docs.status_note() == "Assigned but not evidenced"


def test_manual_contributors_column_awards_points(settings: Settings):
    items = import_clickup_items_from_text(CSV, settings)
    arch = next(i for i in items if i.title == "Design architecture diagram")
    assert arch.manual_override is True
    assert arch.contributors() == ["Mihai Chindriș"]
    assert arch.points_awarded() == 10.0  # 100% of the manual pool


def test_missing_required_columns_returns_empty(settings: Settings):
    assert import_clickup_items_from_text("foo,bar\n1,2\n", settings) == []


def test_global_override_matches_by_title(settings: Settings):
    from contribution_analytics.models import ManualContribution

    settings.manual_overrides = {"write user docs": [ManualContribution("Akira Dheena", None, "docs")]}
    items = import_clickup_items_from_text(CSV, settings)
    docs = next(i for i in items if i.title == "Write user docs")
    assert docs.manual_override is True
    assert docs.contributors() == ["Akira Dheena"]
