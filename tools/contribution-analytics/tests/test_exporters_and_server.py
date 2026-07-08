# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

import json

from contribution_analytics.config import Settings
from contribution_analytics.exporters import (
    PARTICIPATION_CAVEAT,
    to_csv,
    to_json,
    to_markdown,
)
from contribution_analytics.models import (
    ContributionItem,
    ContributorEvidence,
    CreditRole,
    EvidenceSource,
    WorkType,
)
from contribution_analytics.scoring import build_report
from contribution_analytics.server import ReportCache


def _report(settings: Settings):
    items = [
        ContributionItem(
            source="github", kind="issue", identifier="#10", title="Translation endpoint",
            sprint="Sprint 2", work_type=WorkType.CODING, assignees=["Mihai Chindriș"],
            evidence=[
                ContributorEvidence("Ahmed Hassan", CreditRole.IMPLEMENTATION, EvidenceSource.PR_AUTHOR, points=6.0),
                ContributorEvidence("Karen Mariano", CreditRole.REVIEW, EvidenceSource.PR_REVIEW, points=4.0),
            ],
        ),
        ContributionItem(
            source="notion", kind="notion_task", identifier="abc", title="Design mockups",
            sprint="Sprint 2", work_type=WorkType.UX, assignees=["Akira Dheena"], evidence=[],
        ),
    ]
    return build_report(items, settings)


def test_json_roundtrip_has_items(settings: Settings):
    data = json.loads(to_json(_report(settings)))
    assert data["repo"] == "evidence-eu"
    assert len(data["items"]) == 2
    assert "assigned_without_evidence" in data["items"][0]
    assert data["needs_review_count"] == 1


def test_csv_has_role_and_assignment_columns(settings: Settings):
    header = to_csv(_report(settings)).splitlines()[0]
    assert "role:implementation" in header
    assert "assigned_without_evidence_items" in header
    assert "unassigned_contribution_items" in header


def test_markdown_has_assignment_table_and_caveat(settings: Settings):
    md = to_markdown(_report(settings))
    assert "## Assignment vs Actual Contribution" in md
    assert "| Task | Assigned To | Actual Contributors | Evidence | Notes |" in md
    assert "## Participation Caveat" in md
    assert PARTICIPATION_CAVEAT in md
    # Neutral labels only — never judgemental words.
    for banned in ("lazy", "inactive", "failed", "missing"):
        assert banned not in md.lower()
    assert "No evidence found" in md  # neutral label for the empty Notion item


def test_report_cache_refresh(settings: Settings, monkeypatch):
    calls = {"n": 0}

    def fake_generate(s):
        calls["n"] += 1
        return _report(s)

    monkeypatch.setattr("contribution_analytics.server.generate_report", fake_generate)
    cache = ReportCache(settings)
    cache.get()
    cache.get()
    assert calls["n"] == 1
    cache.get(refresh=True)
    assert calls["n"] == 2
