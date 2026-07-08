# SPDX-License-Identifier: AGPL-3.0-or-later
"""Evidence-based scoring engine and report aggregation.

Design goals (from the updated SRS):

* **Assignment ≠ contribution.** Assignees earn nothing on their own; points
  flow only from evidence (PR authorship, reviews, substantial discussion,
  design/documentation artifacts, or a manually verified contribution).
* **Reward the right role.** PR authors get implementation credit, reviewers get
  review credit, substantial commenters get discussion credit.
* **Resist gaming.** Comment-based evidence is capped per member per sprint.
* **Stay neutral.** Items lacking evidence are *flagged for manual review* — no
  judgemental language, ever.
* **Be transparent.** Every score decomposes by role, work type, sprint and
  source, and the report keeps the full assignment-vs-evidence item list.
"""

from __future__ import annotations

import math
from collections import defaultdict
from datetime import UTC, datetime

from .config import Settings
from .models import (
    ROLE_TO_WORK_TYPE,
    ContributionItem,
    CreditRole,
    EvidenceSource,
    MemberReport,
    Report,
)

_CAPPED_SOURCES = {
    EvidenceSource.ISSUE_COMMENT,
    EvidenceSource.PR_REVIEW_COMMENT,
    EvidenceSource.NOTION_COMMENT,
}


def _apply_comment_caps(items: list[ContributionItem], cap: float) -> dict[str, float]:
    """Cap low-effort comment evidence per (member, sprint). Returns removed pts."""

    capped_totals: dict[str, float] = defaultdict(float)
    if cap <= 0:
        return dict(capped_totals)

    buckets: dict[tuple[str, str], list] = defaultdict(list)
    for item in items:
        for ev in item.evidence:
            if ev.source in _CAPPED_SOURCES:
                buckets[(ev.member, item.sprint)].append(ev)

    for (member, _sprint), group in buckets.items():
        raw_total = sum(ev.points for ev in group)
        if raw_total > cap and raw_total > 0:
            factor = cap / raw_total
            capped_totals[member] += raw_total - cap
            for ev in group:
                ev.points = round(ev.points * factor, 4)
    return dict(capped_totals)


def _balance_index(by_work_type: dict[str, float]) -> float:
    values = [v for v in by_work_type.values() if v > 0]
    if len(values) <= 1:
        return 0.0
    total = sum(values)
    entropy = -sum((v / total) * math.log(v / total) for v in values)
    return round(entropy / math.log(len(values)), 3)


def build_report(
    items: list[ContributionItem],
    settings: Settings,
) -> Report:
    """Aggregate evidence-based items into a full participation :class:`Report`."""

    capped_totals = _apply_comment_caps(items, settings.scoring.comment_cap_per_sprint)

    members: dict[str, MemberReport] = {}
    sprints: set[str] = set()
    sources: set[str] = set()
    contributed_items: dict[str, set[str]] = defaultdict(set)

    def member_report(name: str) -> MemberReport:
        return members.setdefault(name, MemberReport(member=name))

    for item in items:
        sprints.add(item.sprint)
        sources.add(item.source)
        contributors = set(item.contributors())

        for ev in item.evidence:
            mr = member_report(ev.member)
            mr.total_score += ev.points
            mr.evidence_count += 1
            mr.by_role[ev.role.value] = mr.by_role.get(ev.role.value, 0.0) + ev.points
            wt = ROLE_TO_WORK_TYPE.get(ev.role, ev.role.value)
            wt_key = wt.value if hasattr(wt, "value") else str(wt)
            mr.by_work_type[wt_key] = mr.by_work_type.get(wt_key, 0.0) + ev.points
            mr.by_sprint[item.sprint] = mr.by_sprint.get(item.sprint, 0.0) + ev.points
            mr.by_source[item.source] = mr.by_source.get(item.source, 0.0) + ev.points
            contributed_items[ev.member].add(item.identifier)

        # Assignment-vs-evidence bookkeeping.
        for assignee in item.assignees:
            if assignee not in contributors:
                member_report(assignee).assigned_without_evidence_items += 1
        for contributor in contributors:
            if contributor not in set(item.assignees):
                member_report(contributor).unassigned_contribution_items += 1

    for name, mr in members.items():
        mr.total_score = round(mr.total_score, 2)
        mr.items_contributed = len(contributed_items.get(name, set()))
        mr.by_role = {k: round(v, 2) for k, v in mr.by_role.items()}
        mr.by_work_type = {k: round(v, 2) for k, v in mr.by_work_type.items()}
        mr.by_sprint = {k: round(v, 2) for k, v in mr.by_sprint.items()}
        mr.by_source = {k: round(v, 2) for k, v in mr.by_source.items()}
        mr.capped_points = round(capped_totals.get(name, 0.0), 2)
        mr.balance_index = _balance_index(mr.by_work_type)

    ranked = sorted(members.values(), key=lambda m: m.total_score, reverse=True)

    needs_review = [i for i in items if i.needs_manual_review()]
    total_evidence = sum(len(i.evidence) for i in items)

    warnings: list[str] = []
    if not settings.github_token:
        warnings.append("No GITHUB_TOKEN set — GitHub API limited to 60 requests/hour.")
    if needs_review:
        warnings.append(
            f"{len(needs_review)} item(s) have no contribution evidence yet and are "
            "flagged for manual review."
        )
    unassigned = sum(1 for i in items if i.sprint == "unassigned")
    if unassigned:
        warnings.append(f"{unassigned} item(s) could not be mapped to a sprint.")
    if not items:
        warnings.append("No contribution items were imported — check source configuration.")

    present_roles = [r for r in CreditRole.values() if any(r in m.by_role for m in ranked)]
    present_work_types = _present_work_types(ranked)

    return Report(
        generated_at=datetime.now(UTC),
        owner=settings.github_owner,
        repo=settings.github_repo,
        members=ranked,
        items=sorted(items, key=lambda i: i.points_awarded(), reverse=True),
        sprints=_order_sprints(sprints, settings),
        work_types=present_work_types,
        roles=present_roles,
        sources=sorted(sources),
        total_items=len(items),
        total_evidence=total_evidence,
        needs_review_count=len(needs_review),
        warnings=warnings,
    )


def _present_work_types(members: list[MemberReport]) -> list[str]:
    from .models import WorkType

    return [w for w in WorkType.values() if any(w in m.by_work_type for m in members)]


def _order_sprints(sprints: set[str], settings: Settings) -> list[str]:
    canonical_order = [name for name, _s, _e in settings.sprints]
    ordered = [s for s in canonical_order if s in sprints]
    extras = sorted(s for s in sprints if s not in canonical_order)
    return ordered + extras
