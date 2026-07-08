# SPDX-License-Identifier: AGPL-3.0-or-later
"""Classify a contribution into a :class:`WorkType`.

Classification is a two-stage heuristic:

1. **Labels/tags** — the strongest signal. GitHub labels and Notion tags such
   as ``documentation``, ``bug``, ``ux``, ``architecture`` map directly.
2. **Keywords** — scanned in the title/body when labels are inconclusive.

This is intentionally transparent and rule-based (no LLM) so results are
reproducible and auditable for a capstone grade.
"""

from __future__ import annotations

import re

from .models import CreditRole, WorkType

# Ordered by specificity: earlier categories win ties for label matching.
_LABEL_MAP: dict[str, WorkType] = {
    # documentation
    "documentation": WorkType.DOCUMENTATION,
    "docs": WorkType.DOCUMENTATION,
    "doc": WorkType.DOCUMENTATION,
    "srs": WorkType.DOCUMENTATION,
    "adr": WorkType.ARCHITECTURE,
    "writing": WorkType.DOCUMENTATION,
    # architecture
    "architecture": WorkType.ARCHITECTURE,
    "design": WorkType.ARCHITECTURE,
    "infra": WorkType.ARCHITECTURE,
    "infrastructure": WorkType.ARCHITECTURE,
    "refactor": WorkType.ARCHITECTURE,
    # qa / testing
    "qa": WorkType.QA,
    "test": WorkType.QA,
    "testing": WorkType.QA,
    "tests": WorkType.QA,
    "e2e": WorkType.QA,
    "benchmark": WorkType.QA,
    "bug": WorkType.QA,
    "accessibility": WorkType.QA,
    "a11y": WorkType.QA,
    "security": WorkType.QA,
    # ux
    "ux": WorkType.UX,
    "ui": WorkType.UX,
    "design-ui": WorkType.UX,
    "frontend": WorkType.UX,
    "storybook": WorkType.UX,
    # planning
    "planning": WorkType.PLANNING,
    "plan": WorkType.PLANNING,
    "sprint": WorkType.PLANNING,
    "epic": WorkType.PLANNING,
    "roadmap": WorkType.PLANNING,
    "chore": WorkType.PLANNING,
    "management": WorkType.PLANNING,
    # review
    "review": WorkType.REVIEW,
    # coding
    "feature": WorkType.CODING,
    "enhancement": WorkType.CODING,
    "backend": WorkType.CODING,
    "api": WorkType.CODING,
    "code": WorkType.CODING,
    "translation": WorkType.CODING,
    "ocr": WorkType.CODING,
    "rag": WorkType.CODING,
}

# Keyword → WorkType, applied to lowercased title text. Word-boundary matched.
_KEYWORD_MAP: list[tuple[str, WorkType]] = [
    (r"\bdocument(ation|ed|s)?\b", WorkType.DOCUMENTATION),
    (r"\breadme\b", WorkType.DOCUMENTATION),
    (r"\bwrite[- ]?up\b", WorkType.DOCUMENTATION),
    (r"\barchitect(ure|ural)?\b", WorkType.ARCHITECTURE),
    (r"\bdesign\b", WorkType.ARCHITECTURE),
    (r"\brefactor\b", WorkType.ARCHITECTURE),
    (r"\bmigrat(e|ion)\b", WorkType.ARCHITECTURE),
    (r"\btest(s|ing)?\b", WorkType.QA),
    (r"\bbench(mark)?\b", WorkType.QA),
    (r"\bbug\b", WorkType.QA),
    (r"\bfix\b", WorkType.QA),
    (r"\baccessibility\b", WorkType.QA),
    (r"\bqa\b", WorkType.QA),
    (r"\bux\b", WorkType.UX),
    (r"\bui\b", WorkType.UX),
    (r"\bfrontend\b", WorkType.UX),
    (r"\bstorybook\b", WorkType.UX),
    (r"\bcomponent\b", WorkType.UX),
    (r"\bplan(ning)?\b", WorkType.PLANNING),
    (r"\bsprint\b", WorkType.PLANNING),
    (r"\bepic\b", WorkType.PLANNING),
    (r"\bbacklog\b", WorkType.PLANNING),
    (r"\breview\b", WorkType.REVIEW),
    (r"\bimplement\b", WorkType.CODING),
    (r"\bfeature\b", WorkType.CODING),
    (r"\bendpoint\b", WorkType.CODING),
    (r"\bservice\b", WorkType.CODING),
    (r"\bapi\b", WorkType.CODING),
]


def classify(
    title: str,
    labels: list[str] | None = None,
    default: WorkType = WorkType.CODING,
) -> WorkType:
    """Classify an item into a :class:`WorkType`.

    Args:
        title: Item title / summary text.
        labels: Labels or tags attached to the item.
        default: Category to fall back to when nothing matches. Defaults to
            ``CODING`` for GitHub-ish items; callers pass ``OTHER`` for comments.
    """

    labels = labels or []
    for label in labels:
        key = label.strip().lower()
        if key in _LABEL_MAP:
            return _LABEL_MAP[key]
        # Handle "type: docs" / "area/frontend" style labels.
        for sep in (":", "/", " "):
            if sep in key:
                tail = key.split(sep)[-1].strip()
                if tail in _LABEL_MAP:
                    return _LABEL_MAP[tail]

    text = (title or "").lower()
    for pattern, work_type in _KEYWORD_MAP:
        if re.search(pattern, text):
            return work_type

    return default


# Keyword → CreditRole for parsing free-text manual "contribution type" values
# such as "UX / QA", "backend review", "docs".
_ROLE_KEYWORDS: list[tuple[str, CreditRole]] = [
    (r"review", CreditRole.REVIEW),
    (r"\bqa\b|test|quality", CreditRole.QA),
    (r"ux|ui|design|figma|stitch", CreditRole.DESIGN),
    (r"doc", CreditRole.DOCUMENTATION),
    (r"architect|infra", CreditRole.ARCHITECTURE),
    (r"plan|discuss|coordinat|manage", CreditRole.PLANNING),
    (r"implement|backend|frontend|code|dev|feature|fix", CreditRole.IMPLEMENTATION),
]


def role_from_type_text(text: str, default: CreditRole = CreditRole.OTHER) -> CreditRole:
    """Map a free-text contribution-type string to a :class:`CreditRole`.

    Returns the first matching role (order = specificity). Used for manual
    overrides where a human wrote e.g. "70%, UX / QA".
    """

    low = (text or "").lower()
    for pattern, role in _ROLE_KEYWORDS:
        if re.search(pattern, low):
            return role
    return default
