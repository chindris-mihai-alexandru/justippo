# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from contribution_analytics.config import Settings
from contribution_analytics.models import (
    ContributionItem,
    ContributorEvidence,
    CreditRole,
    EvidenceSource,
    WorkType,
)
from contribution_analytics.scoring import build_report


def _ev(member, source, role, points, actor=None):
    return ContributorEvidence(
        member=member, role=role, source=source, points=points, raw_actor=actor or member
    )


def _item(identifier, sprint="Sprint 1", source="github", assignees=None, evidence=None, work_type=WorkType.CODING):
    return ContributionItem(
        source=source, kind="issue", identifier=identifier, title=identifier,
        sprint=sprint, work_type=work_type, assignees=assignees or [], evidence=evidence or [],
    )


def test_score_sums_evidence_points(settings: Settings):
    items = [
        _item("#1", evidence=[
            _ev("Ahmed Hassan", EvidenceSource.PR_AUTHOR, CreditRole.IMPLEMENTATION, 6.0),
            _ev("Karen Mariano", EvidenceSource.PR_REVIEW, CreditRole.REVIEW, 4.0),
        ]),
    ]
    report = build_report(items, settings)
    assert report.members[0].member == "Ahmed Hassan"
    assert report.members[0].total_score == 6.0
    assert report.members[1].total_score == 4.0
    assert report.members[0].by_role == {"implementation": 6.0}


def test_assignment_without_evidence_flagged(settings: Settings):
    item = _item("#2", assignees=["Mihai Chindriș"], evidence=[
        _ev("Ahmed Hassan", EvidenceSource.PR_AUTHOR, CreditRole.IMPLEMENTATION, 6.0),
    ])
    report = build_report([item], settings)
    mihai = next(m for m in report.members if m.member == "Mihai Chindriș")
    ahmed = next(m for m in report.members if m.member == "Ahmed Hassan")
    assert mihai.assigned_without_evidence_items == 1
    assert mihai.total_score == 0.0
    assert ahmed.unassigned_contribution_items == 1


def test_needs_review_count(settings: Settings):
    items = [_item("#3", assignees=["Akira Dheena"], evidence=[]), _item("#4", evidence=[
        _ev("Karen Mariano", EvidenceSource.PR_AUTHOR, CreditRole.IMPLEMENTATION, 3.0)])]
    report = build_report(items, settings)
    assert report.needs_review_count == 1


def test_comment_cap_per_sprint(settings: Settings):
    # 20 issue comments * 1.0 = 20 raw, capped at 8 per member/sprint.
    evs = [_ev("Ahmed Hassan", EvidenceSource.ISSUE_COMMENT, CreditRole.DISCUSSION, 1.0) for _ in range(20)]
    report = build_report([_item("#5", evidence=evs)], settings)
    ahmed = report.members[0]
    assert ahmed.total_score == 8.0
    assert ahmed.capped_points == 12.0


def test_balance_index(settings: Settings):
    item = _item("#6", evidence=[
        _ev("Akira Dheena", EvidenceSource.PR_AUTHOR, CreditRole.IMPLEMENTATION, 5.0),
        _ev("Akira Dheena", EvidenceSource.PR_REVIEW, CreditRole.REVIEW, 5.0),
    ])
    report = build_report([item], settings)
    assert report.members[0].balance_index == 1.0


def test_items_contributed_distinct(settings: Settings):
    items = [
        _item("#7", evidence=[_ev("Karen Mariano", EvidenceSource.PR_AUTHOR, CreditRole.IMPLEMENTATION, 3.0)]),
        _item("#8", evidence=[_ev("Karen Mariano", EvidenceSource.PR_REVIEW, CreditRole.REVIEW, 4.0)]),
    ]
    report = build_report(items, settings)
    assert report.members[0].items_contributed == 2


def test_empty_report_warns(settings: Settings):
    report = build_report([], settings)
    assert report.total_items == 0
    assert any("No contribution items" in w for w in report.warnings)
