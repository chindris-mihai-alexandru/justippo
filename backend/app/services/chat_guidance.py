# SPDX-License-Identifier: AGPL-3.0-or-later
"""Deterministic, verified next-step guidance for empty chat retrievals."""

from __future__ import annotations

from typing import TypedDict


class GuidanceOption(TypedDict):
    label: str
    query: str


class GuidanceReference(TypedDict):
    title: str
    url: str


class ChatGuidance(TypedDict):
    reason: str
    message: str
    question: str
    options: list[GuidanceOption]
    references: list[GuidanceReference]


_SPAIN_MARKERS = ("spain", "spanish", "españa", "espana")
_TAX_MARKERS = ("tax", "taxation", "taxes", "fiscal", "income")


def _contains_any(query: str, markers: tuple[str, ...]) -> bool:
    return any(marker in query for marker in markers)


def build_empty_result_guidance(query: str) -> ChatGuidance:
    """Return safe next steps without asking a model to invent facts or URLs."""
    query = query.strip()[:1_800]
    normalized = query.casefold()
    if _contains_any(normalized, _SPAIN_MARKERS) and _contains_any(normalized, _TAX_MARKERS):
        return {
            "reason": "national_law",
            "message": (
                "I could not find a verified EUR-Lex source that directly answers this question. "
                "Spanish tax obligations are primarily governed by national law and depend on "
                "your residency and source of income."
            ),
            "question": "Which part would you like to explore next?",
            "options": [
                {
                    "label": "Tax residency",
                    "query": "How is individual tax residency determined in Spain?",
                },
                {
                    "label": "Remote employment",
                    "query": "Which EU rules affect a remote employee working from Spain?",
                },
                {
                    "label": "Self-employment",
                    "query": "Which EU rules affect a self-employed person working in Spain?",
                },
            ],
            "references": [
                {
                    "title": "Spanish Tax Agency — tax residency",
                    "url": (
                        "https://sede.agenciatributaria.gob.es/Sede/en_gb/no-residentes/"
                        "residencia-personas-fisicas-juridicas.html"
                    ),
                }
            ],
        }

    return {
        "reason": "no_verified_source",
        "message": (
            "I could not find a verified source that directly answers this question. "
            "The answer may depend on national law or details that are not yet specific enough."
        ),
        "question": "What would you like to clarify?",
        "options": [
            {"label": "Add my status", "query": f"My personal status is relevant to: {query}"},
            {"label": "Focus on EU law", "query": f"Which EU rules apply to: {query}"},
            {"label": "Identify the authority", "query": f"Which authority handles: {query}"},
        ],
        "references": [],
    }
