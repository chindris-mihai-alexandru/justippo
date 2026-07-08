# SPDX-License-Identifier: AGPL-3.0-or-later
"""Core domain models for the contribution analytics engine.

The model is **evidence-centric**: a :class:`ContributionItem` (a GitHub issue,
a linked pull request, or a Notion/ClickUp task) collects
:class:`ContributorEvidence` — concrete proof of *who actually did the work*
(PR authorship, reviews, substantial discussion, design artifacts, or a manually
verified contribution). Assignees are carried only as metadata; they never earn
points unless they also appear in the evidence.

All types are plain dataclasses (no pydantic) so the whole tool runs on the
standard library.
"""

from __future__ import annotations

import enum
from dataclasses import asdict, dataclass, field
from datetime import datetime


class WorkType(enum.StrEnum):
    """High-level category of an item's work (used for classification/labels)."""

    CODING = "coding"
    UX = "ux"
    DOCUMENTATION = "documentation"
    QA = "qa"
    PLANNING = "planning"
    ARCHITECTURE = "architecture"
    REVIEW = "review"
    OTHER = "other"

    @classmethod
    def values(cls) -> list[str]:
        return [w.value for w in cls]


class CreditRole(enum.StrEnum):
    """The *role* a contributor played, inferred from evidence.

    This is what the SRS calls "contribution type": implementation vs review vs
    collaboration/discussion vs design vs documentation, etc.
    """

    IMPLEMENTATION = "implementation"
    REVIEW = "review"
    DISCUSSION = "discussion"
    DESIGN = "design"
    DOCUMENTATION = "documentation"
    QA = "qa"
    PLANNING = "planning"
    ARCHITECTURE = "architecture"
    OTHER = "other"

    @classmethod
    def values(cls) -> list[str]:
        return [r.value for r in cls]


class EvidenceSource(enum.StrEnum):
    """Where a piece of evidence came from (the *how we know* dimension)."""

    PR_AUTHOR = "pr_author"
    PR_COMMIT = "pr_commit"
    PR_REVIEW = "pr_review"
    PR_REVIEW_COMMENT = "pr_review_comment"
    ISSUE_COMMENT = "issue_comment"
    ISSUE_CLOSER = "issue_closer"
    MERGED_BY = "merged_by"
    NOTION_OWNER = "notion_owner"
    NOTION_COMMENT = "notion_comment"
    EVIDENCE_LINK = "evidence_link"
    FIGMA_LINK = "figma_link"
    MANUAL = "manual"


# Map an evidence role to the coarse work-type buckets used in breakdowns.
ROLE_TO_WORK_TYPE: dict[CreditRole, WorkType] = {
    CreditRole.IMPLEMENTATION: WorkType.CODING,
    CreditRole.REVIEW: WorkType.REVIEW,
    CreditRole.DISCUSSION: WorkType.PLANNING,
    CreditRole.DESIGN: WorkType.UX,
    CreditRole.DOCUMENTATION: WorkType.DOCUMENTATION,
    CreditRole.QA: WorkType.QA,
    CreditRole.PLANNING: WorkType.PLANNING,
    CreditRole.ARCHITECTURE: WorkType.ARCHITECTURE,
    CreditRole.OTHER: WorkType.OTHER,
}


@dataclass(slots=True)
class ContributorEvidence:
    """A single, evidence-backed credit to one member for one item."""

    member: str
    role: CreditRole
    source: EvidenceSource
    detail: str = ""
    reference: str = ""
    timestamp: datetime | None = None
    points: float = 0.0
    share: float | None = None  # manual percentage share, if provided
    raw_actor: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        d["role"] = self.role.value
        d["source"] = self.source.value
        d["timestamp"] = self.timestamp.isoformat() if self.timestamp else None
        return d


@dataclass(slots=True)
class ManualContribution:
    """A manually verified contributor entry (from override file or task field)."""

    name: str
    share: float | None = None
    contribution_type: str = ""


@dataclass(slots=True)
class ContributionItem:
    """A unit of work (issue / PR / task) with assignment metadata + evidence."""

    source: str  # github | notion | clickup
    kind: str  # issue | pull_request | notion_task | clickup_task
    identifier: str  # "#32", "PR#42", notion id, task title
    title: str
    url: str = ""
    state: str = ""
    sprint: str = "unassigned"
    work_type: WorkType = WorkType.OTHER
    labels: list[str] = field(default_factory=list)
    assignees: list[str] = field(default_factory=list)  # metadata only
    linked_prs: list[str] = field(default_factory=list)
    evidence: list[ContributorEvidence] = field(default_factory=list)
    manual_override: bool = False

    # ── Derived helpers ──────────────────────────────────────────────────────
    def contributors(self) -> list[str]:
        seen: list[str] = []
        for ev in self.evidence:
            if ev.member not in seen:
                seen.append(ev.member)
        return seen

    def points_awarded(self) -> float:
        return round(sum(ev.points for ev in self.evidence), 2)

    def roles(self) -> list[str]:
        seen: list[str] = []
        for ev in self.evidence:
            if ev.role.value not in seen:
                seen.append(ev.role.value)
        return seen

    def evidence_sources(self) -> list[str]:
        seen: list[str] = []
        for ev in self.evidence:
            if ev.source.value not in seen:
                seen.append(ev.source.value)
        return seen

    def needs_manual_review(self) -> bool:
        return len(self.evidence) == 0

    def assigned_without_evidence(self) -> list[str]:
        contributors = set(self.contributors())
        return [a for a in self.assignees if a not in contributors]

    def unassigned_contributors(self) -> list[str]:
        assignees = set(self.assignees)
        return [c for c in self.contributors() if c not in assignees]

    def status_note(self) -> str:
        """Neutral, non-judgemental status label."""
        if self.manual_override:
            return "Manually verified"
        if self.needs_manual_review():
            if self.assignees:
                return "Assigned but not evidenced"
            return "No evidence found"
        if self.unassigned_contributors():
            return "Unassigned contributor detected"
        return "Evidence-backed"

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "kind": self.kind,
            "identifier": self.identifier,
            "title": self.title,
            "url": self.url,
            "state": self.state,
            "sprint": self.sprint,
            "work_type": self.work_type.value,
            "labels": self.labels,
            "assignees": self.assignees,
            "linked_prs": self.linked_prs,
            "evidence": [ev.to_dict() for ev in self.evidence],
            "manual_override": self.manual_override,
            "contributors": self.contributors(),
            "roles": self.roles(),
            "evidence_sources": self.evidence_sources(),
            "points_awarded": self.points_awarded(),
            "needs_manual_review": self.needs_manual_review(),
            "assigned_without_evidence": self.assigned_without_evidence(),
            "unassigned_contributors": self.unassigned_contributors(),
            "status_note": self.status_note(),
        }


@dataclass(slots=True)
class MemberReport:
    """Aggregated participation for one team member (evidence-based)."""

    member: str
    total_score: float = 0.0
    evidence_count: int = 0
    items_contributed: int = 0
    by_role: dict[str, float] = field(default_factory=dict)
    by_work_type: dict[str, float] = field(default_factory=dict)
    by_sprint: dict[str, float] = field(default_factory=dict)
    by_source: dict[str, float] = field(default_factory=dict)
    capped_points: float = 0.0
    balance_index: float = 0.0
    assigned_without_evidence_items: int = 0
    unassigned_contribution_items: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class Report:
    """The full evidence-based participation report."""

    generated_at: datetime
    owner: str
    repo: str
    members: list[MemberReport] = field(default_factory=list)
    items: list[ContributionItem] = field(default_factory=list)
    sprints: list[str] = field(default_factory=list)
    work_types: list[str] = field(default_factory=list)
    roles: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    total_items: int = 0
    total_evidence: int = 0
    needs_review_count: int = 0
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "generated_at": self.generated_at.isoformat(),
            "owner": self.owner,
            "repo": self.repo,
            "members": [m.to_dict() for m in self.members],
            "items": [i.to_dict() for i in self.items],
            "sprints": self.sprints,
            "work_types": self.work_types,
            "roles": self.roles,
            "sources": self.sources,
            "total_items": self.total_items,
            "total_evidence": self.total_evidence,
            "needs_review_count": self.needs_review_count,
            "warnings": self.warnings,
        }
