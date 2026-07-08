# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from contribution_analytics.config import EvidenceScoring
from contribution_analytics.evidence import (
    find_figma_links,
    is_substantial_comment,
    lookup_manual_override,
    manual_to_evidence,
    parse_closing_refs,
    parse_issue_refs,
    parse_manual_contributors,
    parse_pr_links,
)
from contribution_analytics.models import CreditRole, ManualContribution

ALIASES = {
    "Karen Mariano": ["karen"],
    "Mihai Chindriș": ["mihai"],
    "Akira Dheena": ["akira"],
}


def test_parse_closing_and_issue_refs():
    text = "Fixes #32 and relates to #7. Also Closes #14."
    assert parse_closing_refs(text) == {32, 14}
    assert parse_issue_refs(text) == {32, 7, 14}


def test_parse_pr_links():
    text = "see https://github.com/org/repo/pull/42 and .../pull/50"
    assert parse_pr_links("https://github.com/org/repo/pull/42") == {42}
    assert 42 in parse_pr_links(text)


def test_find_figma_links():
    links = find_figma_links("design at https://figma.com/file/abc/x here")
    assert links and "figma.com" in links[0]


def test_parse_manual_contributors_full_syntax():
    parsed = parse_manual_contributors("Karen: 70%, UX / QA; Mihai: 30%, backend review", ALIASES)
    assert parsed[0].name == "Karen Mariano"
    assert parsed[0].share == 70
    assert parsed[0].contribution_type == "UX / QA"
    assert parsed[1].name == "Mihai Chindriș"
    assert parsed[1].share == 30


def test_parse_manual_contributors_name_only():
    parsed = parse_manual_contributors("Akira", ALIASES)
    assert parsed[0].name == "Akira Dheena"
    assert parsed[0].share is None


def test_manual_to_evidence_shares_and_roles():
    sc = EvidenceScoring()
    manual = [ManualContribution("Karen Mariano", 70, "UX / QA"),
              ManualContribution("Mihai Chindriș", 30, "review")]
    ev = manual_to_evidence(manual, sc)
    assert ev[0].points == 7.0
    assert ev[1].points == 3.0
    assert ev[0].role in (CreditRole.DESIGN, CreditRole.QA)  # "UX / QA"
    assert ev[1].role is CreditRole.REVIEW


def test_manual_to_evidence_equal_split_when_no_shares():
    sc = EvidenceScoring()
    ev = manual_to_evidence([ManualContribution("Karen Mariano"), ManualContribution("Akira Dheena")], sc)
    assert ev[0].points == 5.0
    assert ev[1].points == 5.0


def test_is_substantial_comment():
    sc = EvidenceScoring()
    assert is_substantial_comment("x" * 101, sc) is True
    assert is_substantial_comment("short", sc) is False


def test_lookup_manual_override_case_insensitive():
    overrides = {"#10": [ManualContribution("Karen Mariano")]}
    assert lookup_manual_override(["#10", "title"], overrides) is not None
    assert lookup_manual_override(["#99"], overrides) is None
