# SPDX-License-Identifier: AGPL-3.0-or-later
"""Orchestration: gather evidence-based items from every source, build a report.

GitHub is imported first so its PR index can resolve PR links referenced on
Notion tasks (cross-source evidence).
"""

from __future__ import annotations

from .config import Settings
from .models import ContributionItem, Report
from .scoring import build_report
from .sources import (
    import_clickup_items,
    import_github,
    import_notion_items,
)


def collect_items(settings: Settings) -> tuple[list[ContributionItem], list[str]]:
    """Import items from all configured sources with graceful degradation."""

    items: list[ContributionItem] = []
    warnings: list[str] = []
    pr_index: dict = {}

    try:
        gh_items, pr_index = import_github(settings)
        items.extend(gh_items)
        if not gh_items and settings.github_owner:
            warnings.append("GitHub returned no items (check token/owner/repo).")
    except Exception as exc:  # pragma: no cover - defensive
        warnings.append(f"GitHub import failed: {exc}")

    try:
        items.extend(import_notion_items(settings, pr_index=pr_index))
    except Exception as exc:  # pragma: no cover - defensive
        warnings.append(f"Notion import failed: {exc}")

    try:
        items.extend(import_clickup_items(settings))
    except Exception as exc:  # pragma: no cover - defensive
        warnings.append(f"ClickUp import failed: {exc}")

    return items, warnings


def generate_report(settings: Settings) -> Report:
    """Full pipeline: collect items from all sources → aggregate into a report."""

    items, warnings = collect_items(settings)
    report = build_report(items, settings)
    report.warnings = warnings + report.warnings
    return report
