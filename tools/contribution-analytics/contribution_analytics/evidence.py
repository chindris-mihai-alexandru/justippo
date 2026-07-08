# SPDX-License-Identifier: AGPL-3.0-or-later
"""Evidence helpers shared across data sources.

Pure functions (no network) that:
* parse issue references from PR text ("Fixes #32", "Closes #14", bare "#7"),
* detect evidence links (GitHub PRs, Figma/Stitch design artifacts),
* parse a manual ``actual_contributors`` mini-syntax, and
* convert manual contributions into weighted :class:`ContributorEvidence`.
"""

from __future__ import annotations

import re

from .classifier import role_from_type_text
from .config import EvidenceScoring, canonical_member
from .models import (
    ContributorEvidence,
    CreditRole,
    EvidenceSource,
    ManualContribution,
)

# "Fixes #32", "closes #14", "resolved: #9" ... (issue-closing keywords)
_CLOSING_RE = re.compile(
    r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\b[:\s]*#(\d+)", re.IGNORECASE
)
# Any bare issue reference, e.g. "#42".
_ISSUE_REF_RE = re.compile(r"(?<![\w/])#(\d+)")
_GITHUB_PR_RE = re.compile(r"https?://github\.com/[^/\s]+/[^/\s]+/pull/(\d+)")
_FIGMA_RE = re.compile(r"https?://(?:www\.)?(?:figma\.com|stitch\.[^/\s]+)/\S+", re.IGNORECASE)
_URL_RE = re.compile(r"https?://\S+")


def parse_closing_refs(text: str) -> set[int]:
    """Issue numbers referenced with a closing keyword (strong link)."""
    return {int(m) for m in _CLOSING_RE.findall(text or "")}


def parse_issue_refs(text: str) -> set[int]:
    """All bare issue numbers referenced anywhere in the text (weak link)."""
    return {int(m) for m in _ISSUE_REF_RE.findall(text or "")}


def parse_pr_links(text: str) -> set[int]:
    """GitHub PR numbers referenced by full URL (used by Notion evidence)."""
    return {int(m) for m in _GITHUB_PR_RE.findall(text or "")}


def find_figma_links(text: str) -> list[str]:
    return _FIGMA_RE.findall(text or "")


def find_urls(text: str) -> list[str]:
    return _URL_RE.findall(text or "")


def parse_manual_contributors(
    text: str, aliases: dict[str, list[str]]
) -> list[ManualContribution]:
    """Parse the ``actual_contributors`` mini-syntax.

    Accepts entries separated by ``;`` or newlines, each shaped like::

        Karen: 70%, UX / QA
        Mihai: 30%, backend review
        Akira            # name only

    The share (``NN%``) and contribution type are both optional.
    """

    if not text:
        return []
    out: list[ManualContribution] = []
    for chunk in re.split(r"[;\n]", text):
        chunk = chunk.strip()
        if not chunk:
            continue
        name_part, _, rest = chunk.partition(":")
        name = name_part.strip()
        share: float | None = None
        ctype = ""
        if rest:
            share_match = re.search(r"(\d+(?:\.\d+)?)\s*%", rest)
            if share_match:
                share = float(share_match.group(1))
            ctype = re.sub(r"\d+(?:\.\d+)?\s*%", "", rest)
            ctype = ctype.strip().strip(",").strip()
        else:
            # No colon: maybe "Karen 70% UX" or just a bare name.
            share_match = re.search(r"(\d+(?:\.\d+)?)\s*%", name)
            if share_match:
                share = float(share_match.group(1))
                ctype = name[share_match.end() :].strip().strip(",").strip()
                name = name[: share_match.start()].strip()
        if not name:
            continue
        out.append(
            ManualContribution(
                name=canonical_member(name, aliases),
                share=share,
                contribution_type=ctype,
            )
        )
    return out


def manual_to_evidence(
    manual: list[ManualContribution],
    scoring: EvidenceScoring,
    reference: str = "",
) -> list[ContributorEvidence]:
    """Convert manual contributions into weighted evidence.

    Points come from ``scoring.manual_pool``: distributed by the provided
    percentage shares, or split equally when no shares are given. Shares are
    normalised so they always divide the pool proportionally.
    """

    if not manual:
        return []

    shares = [m.share for m in manual]
    have_shares = any(s is not None for s in shares)
    if have_shares:
        # Clamp negative shares to 0 — they are invalid input.
        filled = [max(0.0, s if s is not None else 0.0) for s in shares]
        total = sum(filled)
        # If total is 0 (all shares were 0 or negative), split equally.
        if total > 0:
            weights = [s / total for s in filled]
        else:
            weights = [1.0 / len(manual)] * len(manual)
    else:
        weights = [1.0 / len(manual)] * len(manual)

    out: list[ContributorEvidence] = []
    for m, w in zip(manual, weights, strict=False):
        role = role_from_type_text(m.contribution_type)
        detail = "manually verified"
        if m.contribution_type:
            detail += f" ({m.contribution_type.strip()})"
        out.append(
            ContributorEvidence(
                member=m.name,
                role=role,
                source=EvidenceSource.MANUAL,
                detail=detail,
                reference=reference,
                points=round(scoring.manual_pool * w, 2),
                share=m.share,
                raw_actor=m.name,
            )
        )
    return out


def lookup_manual_override(
    identifiers: list[str],
    overrides: dict[str, list[ManualContribution]],
) -> list[ManualContribution] | None:
    """Return the manual override matching any of the given identifiers/titles."""

    for ident in identifiers:
        key = (ident or "").strip().lower()
        if key and key in overrides:
            return overrides[key]
    return None


def is_substantial_comment(body: str, scoring: EvidenceScoring) -> bool:
    """A comment counts as discussion evidence only if it is substantial."""
    return len((body or "").strip()) > scoring.substantial_comment_min_chars


def role_default_work_type(role: CreditRole):
    from .models import ROLE_TO_WORK_TYPE

    return ROLE_TO_WORK_TYPE.get(role)
