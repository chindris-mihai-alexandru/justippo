# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from contribution_analytics.classifier import classify, role_from_type_text
from contribution_analytics.models import CreditRole, WorkType


def test_label_takes_priority_over_title():
    # Title screams "code" but the label says documentation.
    assert classify("Implement the new API endpoint", ["documentation"]) is WorkType.DOCUMENTATION


def test_prefixed_label_tail_is_matched():
    assert classify("anything", ["type: docs"]) is WorkType.DOCUMENTATION
    assert classify("anything", ["area/frontend"]) is WorkType.UX


def test_keyword_fallbacks():
    assert classify("Refactor the worker bundle", []) is WorkType.ARCHITECTURE
    assert classify("Add e2e tests for search", []) is WorkType.QA
    assert classify("Sprint 2 planning notes", []) is WorkType.PLANNING
    assert classify("Polish the upload UI component", []) is WorkType.UX


def test_review_keyword():
    assert classify("Code review feedback round", []) is WorkType.REVIEW


def test_default_when_nothing_matches():
    assert classify("misc stuff", []) is WorkType.CODING
    assert classify("misc stuff", [], default=WorkType.OTHER) is WorkType.OTHER


def test_role_from_type_text():
    assert role_from_type_text("UX / QA") is CreditRole.REVIEW or role_from_type_text("UX / QA") is CreditRole.QA
    assert role_from_type_text("backend review") is CreditRole.REVIEW
    assert role_from_type_text("documentation") is CreditRole.DOCUMENTATION
    assert role_from_type_text("backend implementation") is CreditRole.IMPLEMENTATION
    assert role_from_type_text("") is CreditRole.OTHER
