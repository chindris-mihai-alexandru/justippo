# SPDX-License-Identifier: AGPL-3.0-or-later
"""EvidenceEU Contribution Analytics — fair participation reporting.

A dependency-free mini web app that measures team participation across GitHub
Issues/PRs/reviews/comments, Notion sprint tasks, and (optionally) legacy
ClickUp exports. It deliberately avoids relying on commit counts alone, because
meaningful capstone work (UX, documentation, QA, planning, architecture, review)
often produces no commits.

Everything here uses the Python 3.12 standard library only, so it runs with a
bare `python3` — no `pip install` required.
"""

from __future__ import annotations

__version__ = "0.1.0"

from .models import (
    ContributionItem,
    ContributorEvidence,
    CreditRole,
    EvidenceSource,
    ManualContribution,
    MemberReport,
    Report,
    WorkType,
)

__all__ = [
    "ContributionItem",
    "ContributorEvidence",
    "CreditRole",
    "EvidenceSource",
    "ManualContribution",
    "MemberReport",
    "Report",
    "WorkType",
    "__version__",
]
