# SPDX-License-Identifier: AGPL-3.0-or-later
"""Export an evidence-based :class:`Report` to JSON, CSV, or Markdown."""

from __future__ import annotations

import csv
import io
import json

from .models import Report

PARTICIPATION_CAVEAT = (
    "GitHub and Notion assignees were used for planning visibility only. Final "
    "contribution analysis is based on evidence-backed activity such as PR "
    "authorship, reviews, comments, design artifacts, documentation updates, and "
    "manually verified non-code contributions."
)

FAIRNESS_NOTE = (
    "Scores intentionally exclude raw commit counts and task assignment. "
    "Participation is measured from evidence — PR authorship, reviews, "
    "substantial discussion, design/documentation artifacts, and manually "
    "verified contributions — with low-effort signals capped to keep the report "
    "fair. Neutral labels are used throughout; items without evidence are simply "
    "flagged for manual review."
)


def to_json(report: Report, indent: int = 2) -> str:
    return json.dumps(report.to_dict(), indent=indent, ensure_ascii=False)


def to_csv(report: Report) -> str:
    """One row per member with per-role, per-sprint and per-work-type columns."""

    buf = io.StringIO()
    roles = report.roles or []
    work_types = report.work_types or []
    sprints = report.sprints or []
    header = (
        [
            "member",
            "total_score",
            "items_contributed",
            "evidence_count",
            "balance_index",
            "capped_points",
            "assigned_without_evidence_items",
            "unassigned_contribution_items",
        ]
        + [f"role:{r}" for r in roles]
        + [f"type:{w}" for w in work_types]
        + [f"sprint:{s}" for s in sprints]
        + [f"source:{s}" for s in report.sources]
    )
    writer = csv.writer(buf)
    writer.writerow(header)
    for m in report.members:
        row = [
            m.member,
            m.total_score,
            m.items_contributed,
            m.evidence_count,
            m.balance_index,
            m.capped_points,
            m.assigned_without_evidence_items,
            m.unassigned_contribution_items,
        ]
        row += [m.by_role.get(r, 0) for r in roles]
        row += [m.by_work_type.get(w, 0) for w in work_types]
        row += [m.by_sprint.get(s, 0) for s in sprints]
        row += [m.by_source.get(s, 0) for s in report.sources]
        writer.writerow(row)
    return buf.getvalue()


def _contrib_summary(item) -> str:
    parts = []
    for name in item.contributors():
        roles = sorted({ev.role.value for ev in item.evidence if ev.member == name})
        pts = round(sum(ev.points for ev in item.evidence if ev.member == name), 2)
        parts.append(f"{name} ({', '.join(roles)}; {pts} pts)")
    return "; ".join(parts) if parts else "_No evidence found_"


def to_markdown(report: Report) -> str:
    lines: list[str] = []
    lines.append("# EvidenceEU — Contribution Participation Report")
    lines.append("")
    lines.append(f"- **Repository:** `{report.owner}/{report.repo}`")
    lines.append(f"- **Generated:** {report.generated_at.isoformat()}")
    lines.append(f"- **Contribution items:** {report.total_items}")
    lines.append(f"- **Evidence records:** {report.total_evidence}")
    lines.append(f"- **Items needing manual review:** {report.needs_review_count}")
    lines.append(f"- **Sources:** {', '.join(report.sources) or 'none'}")
    lines.append("")

    # Leaderboard.
    lines.append("## Overall participation (evidence-based)")
    lines.append("")
    lines.append("| Rank | Member | Score | Items | Evidence | Balance |")
    lines.append("|------|--------|------:|------:|---------:|--------:|")
    for i, m in enumerate(report.members, start=1):
        lines.append(
            f"| {i} | {m.member} | {m.total_score} | {m.items_contributed} "
            f"| {m.evidence_count} | {m.balance_index} |"
        )
    lines.append("")

    # Contribution-type (role) breakdown.
    if report.roles:
        lines.append("## Contribution-type breakdown (score)")
        lines.append("")
        header = "| Member | " + " | ".join(report.roles) + " |"
        sep = "|--------|" + "|".join(["------:"] * len(report.roles)) + "|"
        lines.append(header)
        lines.append(sep)
        for m in report.members:
            cells = " | ".join(str(m.by_role.get(r, 0)) for r in report.roles)
            lines.append(f"| {m.member} | {cells} |")
        lines.append("")

    # Sprint breakdown.
    if report.sprints:
        lines.append("## Sprint breakdown (score)")
        lines.append("")
        header = "| Member | " + " | ".join(report.sprints) + " |"
        sep = "|--------|" + "|".join(["------:"] * len(report.sprints)) + "|"
        lines.append(header)
        lines.append(sep)
        for m in report.members:
            cells = " | ".join(str(m.by_sprint.get(s, 0)) for s in report.sprints)
            lines.append(f"| {m.member} | {cells} |")
        lines.append("")

    # Assignment vs actual contribution.
    lines.append("## Assignment vs Actual Contribution")
    lines.append("")
    lines.append("| Task | Assigned To | Actual Contributors | Evidence | Notes |")
    lines.append("|------|-------------|---------------------|----------|-------|")
    for item in report.items:
        # Prefix the identifier only when it is a concise ref (#N / PR#N).
        ref = item.identifier
        prefix = f"{ref} " if (ref.startswith("#") or ref.startswith("PR#")) else ""
        task = f"{prefix}{item.title}".strip().replace("|", "\\|")[:80]
        assigned = ", ".join(item.assignees) or "_Unassigned_"
        contributors = _contrib_summary(item).replace("|", "\\|")
        evidence = ", ".join(item.evidence_sources()) or "—"
        note = item.status_note()
        lines.append(f"| {task} | {assigned} | {contributors} | {evidence} | {note} |")
    lines.append("")

    # Participation caveat (verbatim per SRS).
    lines.append("## Participation Caveat")
    lines.append("")
    lines.append(f"> {PARTICIPATION_CAVEAT}")
    lines.append("")

    if report.warnings:
        lines.append("## Notes")
        lines.append("")
        for w in report.warnings:
            lines.append(f"- {w}")
        lines.append("")

    lines.append(f"> {FAIRNESS_NOTE}")
    return "\n".join(lines)
