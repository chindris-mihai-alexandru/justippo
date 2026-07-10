# SPDX-License-Identifier: AGPL-3.0-or-later
"""Configuration for the contribution analytics tool.

All settings come from environment variables (12-factor style) with sensible
EvidenceEU defaults, so the tool is useful out of the box for this capstone but
reusable for any repo.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import date

from .models import ManualContribution

# ── Sprint windows ────────────────────────────────────────────────────────────
DEFAULT_SPRINTS: list[tuple[str, date, date]] = [
    ("Sprint 1", date(2026, 5, 5), date(2026, 6, 1)),
    ("Sprint 2", date(2026, 6, 2), date(2026, 6, 28)),
    ("Sprint 3", date(2026, 6, 29), date(2026, 7, 12)),
]

# ── Team identity aliases ─────────────────────────────────────────────────────
DEFAULT_MEMBER_ALIASES: dict[str, list[str]] = {
    "Mihai Chindriș": ["chindris-mihai-alexandru", "mihai chindris", "mihai", "mc146"],
    "Karen Mariano": ["karen mariano", "karen", "kmariano", "karenmariano"],
    "Ahmed Hassan": ["ahmed hassan", "ahmed", "ahassan", "ahmedhassan", "ahmedhassan-dev"],
    "Akira Dheena": ["akiradheena-pro", "akira dheena", "akira", "adheena"],
}


def _load_json_env(name: str) -> dict | None:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


@dataclass(slots=True)
class EvidenceScoring:
    """Points awarded per kind of evidence, plus caps and thresholds.

    Assignment earns nothing on its own — there is deliberately no "assignee"
    weight here. Points flow only from evidence of actual work.
    """

    pr_author: float = 3.0
    pr_author_merged_bonus: float = 3.0
    pr_commit_coauthor: float = 2.0
    pr_review: float = 4.0
    pr_review_comment: float = 1.0
    issue_comment: float = 1.0
    issue_closer: float = 2.0
    merged_by: float = 1.0
    notion_owner: float = 0.0  # metadata only by default
    notion_comment: float = 1.0
    design_link: float = 4.0
    manual_pool: float = 10.0
    substantial_comment_min_chars: int = 100
    comment_cap_per_sprint: float = 8.0


@dataclass(slots=True)
class Settings:
    """Runtime configuration resolved from the environment."""

    github_token: str = ""
    github_owner: str = ""
    github_repo: str = ""

    notion_token: str = ""
    notion_database_id: str = ""

    clickup_export_path: str = ""
    manual_overrides_path: str = ""

    member_aliases: dict[str, list[str]] = field(
        default_factory=lambda: {k: list(v) for k, v in DEFAULT_MEMBER_ALIASES.items()}
    )
    sprints: list[tuple[str, date, date]] = field(default_factory=lambda: list(DEFAULT_SPRINTS))
    scoring: EvidenceScoring = field(default_factory=EvidenceScoring)
    manual_overrides: dict[str, list[ManualContribution]] = field(default_factory=dict)

    host: str = "127.0.0.1"
    port: int = 8777

    @classmethod
    def from_env(cls) -> Settings:
        try:
            port = int(os.environ.get("CONTRIB_PORT", "8777"))
        except (ValueError, TypeError):
            port = 8777
        settings = cls(
            github_token=os.environ.get("GITHUB_TOKEN", ""),
            github_owner=os.environ.get("GITHUB_OWNER", "chindris-mihai-alexandru"),
            github_repo=os.environ.get("GITHUB_REPO", "evidence-eu"),
            notion_token=os.environ.get("NOTION_TOKEN", ""),
            notion_database_id=os.environ.get(
                "NOTION_DATABASE_ID", "38cbf1cf330681b484d0c68d7fc9505c"
            ),
            clickup_export_path=os.environ.get("CLICKUP_EXPORT_PATH", ""),
            manual_overrides_path=os.environ.get("CONTRIB_MANUAL_OVERRIDES", ""),
            host=os.environ.get("CONTRIB_HOST", "127.0.0.1"),
            port=port,
        )

        override = _load_json_env("CONTRIB_MEMBER_ALIASES")
        if override:
            for canonical, aliases in override.items():
                if isinstance(aliases, list):
                    settings.member_aliases[canonical] = [str(a) for a in aliases]

        settings.manual_overrides = load_manual_overrides(
            settings.manual_overrides_path, settings.member_aliases
        )
        return settings


def load_manual_overrides(
    path: str, aliases: dict[str, list[str]]
) -> dict[str, list[ManualContribution]]:
    """Load a manual-overrides JSON file.

    Format::

        {
          "#32": [{"name": "Karen", "share": 70, "type": "UX / QA"},
                  {"name": "Mihai", "share": 30, "type": "backend review"}],
          "Build OCR benchmark": [{"name": "Akira", "type": "qa"}]
        }

    Keys are item identifiers (``#N``, ``PR#N``, Notion id/title, or task title,
    matched case-insensitively). Returns ``{}`` when the path is empty/missing.
    """

    if not path or not os.path.exists(path):
        return {}
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, dict):
        return {}

    out: dict[str, list[ManualContribution]] = {}
    for key, entries in raw.items():
        if not isinstance(entries, list):
            continue
        parsed: list[ManualContribution] = []
        for entry in entries:
            if isinstance(entry, str):
                parsed.append(ManualContribution(name=canonical_member(entry, aliases)))
            elif isinstance(entry, dict) and entry.get("name"):
                share = entry.get("share")
                try:
                    share_val = float(share) if share is not None else None
                except (ValueError, TypeError):
                    share_val = None
                parsed.append(
                    ManualContribution(
                        name=canonical_member(str(entry["name"]), aliases),
                        share=share_val,
                        contribution_type=str(entry.get("type", "")),
                    )
                )
        if parsed:
            out[str(key).strip().lower()] = parsed
    return out


def canonical_member(raw: str, aliases: dict[str, list[str]]) -> str:
    """Resolve any handle to its canonical member name."""

    if not raw:
        return "unknown"
    needle = raw.strip().lower()
    for canonical, alias_list in aliases.items():
        if needle == canonical.lower():
            return canonical
        for alias in alias_list:
            if needle == alias.strip().lower():
                return canonical
    return raw.strip()


BOT_ACTORS = {
    "github-actions[bot]",
    "github-actions",
    "dependabot[bot]",
    "dependabot",
    "cursor[bot]",
    "cursoragent",
    "web-flow",
}


def is_bot(raw: str) -> bool:
    if not raw:
        return False
    handle = raw.strip().lower()
    return handle in BOT_ACTORS or handle.endswith("[bot]")


# Team-wide placeholder assignees that are not real contributors (e.g. a Notion
# task assigned to "All" meaning the whole team). Treated as metadata only.
NON_PERSON_ASSIGNEES = {
    "all",
    "everyone",
    "everybody",
    "anyone",
    "team",
    "whole team",
    "all team",
    "unassigned",
    "none",
    "n/a",
    "na",
    "tbd",
}


def is_ignorable_assignee(raw: str) -> bool:
    """True for team-wide placeholder assignees that aren't people."""

    if not raw:
        return True
    return raw.strip().lower() in NON_PERSON_ASSIGNEES
