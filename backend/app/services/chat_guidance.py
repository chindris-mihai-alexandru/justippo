# SPDX-License-Identifier: AGPL-3.0-or-later
"""Deterministic, verified next-step guidance for empty chat retrievals."""

from __future__ import annotations

from typing import Literal, NotRequired, TypedDict


class GuidanceOption(TypedDict):
    label: str
    action: Literal["submit", "compose"]
    query: NotRequired[str]
    prompt: NotRequired[str]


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
_GERMANY_MARKERS = ("germany", "german", "deutschland")
_WORK_PERMIT_MARKERS = ("work permit", "work visa", "employment permit", "work in")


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
                    "action": "submit",
                    "query": "How is individual tax residency determined in Spain?",
                },
                {
                    "label": "Remote employment",
                    "action": "submit",
                    "query": "Which EU rules affect a remote employee working from Spain?",
                },
                {
                    "label": "Self-employment",
                    "action": "submit",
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

    if _contains_any(normalized, _GERMANY_MARKERS) and _contains_any(
        normalized, _WORK_PERMIT_MARKERS
    ):
        return {
            "reason": "national_law",
            "message": (
                "I could not find a verified source that directly answers this question. "
                "The applicable route depends on your citizenship and employment situation."
            ),
            "question": "Tell me which situation applies to you:",
            "options": [
                {
                    "label": "Add my status",
                    "action": "compose",
                    "prompt": (
                        "Describe your citizenship, where you currently live, whether you have "
                        "a German job offer, and the type of work you plan to do."
                    ),
                },
                {
                    "label": "EU/EEA/Swiss citizen",
                    "action": "submit",
                    "query": "I am an EU, EEA, or Swiss citizen and want to work in Germany.",
                },
                {
                    "label": "Non-EU with job offer",
                    "action": "submit",
                    "query": "I am a non-EU citizen and already have a job offer in Germany.",
                },
                {
                    "label": "Non-EU without job offer",
                    "action": "submit",
                    "query": "I am a non-EU citizen and do not yet have a job offer in Germany.",
                },
            ],
            "references": [],
        }

    return {
        "reason": "no_verified_source",
        "message": (
            "I could not find a verified source that directly answers this question. "
            "The answer may depend on national law or details that are not yet specific enough."
        ),
        "question": "What would you like to clarify?",
        "options": [
            {
                "label": "Add my status",
                "action": "compose",
                "prompt": (
                    "Add the country, your citizenship or residence status, and the outcome "
                    "you want."
                ),
            },
            {
                "label": "Focus on EU law",
                "action": "submit",
                "query": f"Which EU rules apply to: {query}",
            },
            {
                "label": "Identify the authority",
                "action": "submit",
                "query": f"Which authority handles: {query}",
            },
        ],
        "references": [],
    }
