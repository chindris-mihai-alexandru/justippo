# SPDX-License-Identifier: AGPL-3.0-or-later
"""Deterministic, verified next-step guidance for empty chat retrievals.

Linus DEC-0059 adaptation: enforce_citation_grounding() provides claim-level
citation validation against known D1 documents. Soft refusal via guidance
fallback (not hard error) — product can escalate to hard refusal later.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Literal, NotRequired, TypedDict

# ── Grounding gate (Linus DEC-0059 adaptation) ────────────────────────────────


class GroundedClaim(TypedDict):
    claim: str
    grounded: bool
    matched_doc_ids: list[str]
    matched_entities: list[str]
    reason: str


class GroundingVerdict(TypedDict):
    verdict: Literal["pass", "partial", "fail"]
    claims: list[GroundedClaim]
    ungrounded_count: int
    total_claims: int


@dataclass
class GroundingConfig:
    enabled: bool = False
    min_confidence: float = 0.5
    soft_refusal: bool = True


_CLAIM_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def extract_known_doc_ids(results: list[dict[str, Any]]) -> set[str]:
    return {
        str(r.get("document_id") or r.get("id", ""))
        for r in results
        if r.get("document_id") or r.get("id")
    }


def build_grounding_verdict(
    full_answer: str,
    results: list[dict[str, Any]],
    config: GroundingConfig,
    entity_mentions: set[str] | None = None,
) -> GroundingVerdict:
    known_ids = extract_known_doc_ids(results)
    return enforce_citation_grounding(
        full_answer,
        known_doc_ids=known_ids,
        entity_mentions=entity_mentions,
        config=config,
    )


def enforce_citation_grounding(
    claim_text: str,
    known_doc_ids: set[str] | None = None,
    entity_mentions: set[str] | None = None,
    config: GroundingConfig | None = None,
) -> GroundingVerdict:
    """Split output into claims and validate each against known sources.

    Linus DEC-0059 adaptation: soft refusal only (returns guidance fallback
    signal, never a hard error). Cross-run confidence calibration deferred.

    Args:
        claim_text: The LLM-generated answer text to validate.
        known_doc_ids: Document IDs returned by the RAG query.
        entity_mentions: Entity names detected in the user query.
        config: Grounding configuration (feature-flagged by default).

    Returns:
        GroundingVerdict with per-claim grounding status and overall verdict.
    """
    cfg = config or GroundingConfig()
    if not cfg.enabled or not claim_text:
        return {
            "verdict": "pass",
            "claims": [],
            "ungrounded_count": 0,
            "total_claims": 0,
        }

    known_ids = known_doc_ids or set()
    entities = entity_mentions or set()
    sentences = [s.strip() for s in _CLAIM_SPLIT_RE.split(claim_text) if s.strip()]
    claims: list[GroundedClaim] = []
    ungrounded = 0

    for sentence in sentences:
        lowered = sentence.lower()
        matched_docs = [d for d in known_ids if d.lower() in lowered]
        matched_ents = [e for e in entities if e.lower() in lowered]
        if matched_docs or matched_ents:
            claims.append(
                {
                    "claim": sentence,
                    "grounded": True,
                    "matched_doc_ids": matched_docs,
                    "matched_entities": matched_ents,
                    "reason": "supported_by_sources",
                }
            )
        else:
            ungrounded += 1
            claims.append(
                {
                    "claim": sentence,
                    "grounded": False,
                    "matched_doc_ids": [],
                    "matched_entities": [],
                    "reason": "no_matching_source",
                }
            )

    if ungrounded == 0:
        verdict: Literal["pass", "partial", "fail"] = "pass"
    elif ungrounded < len(sentences):
        verdict = "partial"
    else:
        verdict = "fail"

    return {
        "verdict": verdict,
        "claims": claims,
        "ungrounded_count": ungrounded,
        "total_claims": len(sentences),
    }


# ── Existing guidance types (unchanged) ───────────────────────────────────────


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


_SPAN_MARKERS = ("spain", "spanish", "españa", "espana")
_TAX_MARKERS = ("tax", "taxation", "taxes", "fiscal", "income")
_IMMIGRATION_MARKERS = ("immigration", "migrant", "migration", "policy", "policies")
_STUDENT_VISA_MARKERS = (
    "student visa",
    "student visas",
    "study visa",
    "study visas",
    "study in",
    "university",
    "erasmus",
)
_GERMANY_MARKERS = ("germany", "german", "deutschland")
_WORK_PERMIT_MARKERS = (
    "work permit",
    "work visa",
    "employment permit",
    "work in",
    "residence permit",
    "residence card",
    "residence title",
    "job offer",
)


def _contains_any(query: str, markers: tuple[str, ...]) -> bool:
    return any(marker in query for marker in markers)


def _is_followup_answer(query: str) -> bool:
    """Detect if the query is a personal status declaration (answer to clarification).

    Matches answers like:
    - "I am a non-EU citizen and already have a job offer in Germany."
    - "I have a German job offer."
    - "My nationality is Brazilian."

    Does NOT match goal/questions like:
    - "I want to work in Germany" (goal)
    - "I need a residence permit" (need)
    - "How do I get a work permit?" (question)
    - "I am an EU citizen and want to work in Germany" (guidance option - has goal)
    - "I am a non-EU citizen and already have a job offer in Germany" (guidance option - has goal)
    """
    normalized = query.strip().casefold()

    # Questions (what, how, which, what are, what is, etc.) are NOT followup answers
    if normalized.startswith(
        ("what ", "how ", "which ", "why ", "when ", "where ", "who ", "can ", "do ", "does ")
    ):
        return False

    # Guidance option queries contain goals/intents - these are NEW questions, not answers
    goal_phrases = (
        "want to",
        "need to",
        "looking for",
        "wish to",
        "plan to",
        "intend to",
        "would like to",
        "hope to",
    )
    if any(gp in normalized for gp in goal_phrases):
        return False

    # Personal status declarations - answers to "what is your status?" type questions
    status_starts = (
        "i am a ",
        "i am an ",
        "i am ",
        "i have a ",
        "i have ",
        "my ",
        "i hold ",
        "i possess ",
        "i'm a ",
        "i'm an ",
    )

    # Must start with status declaration AND contain status-related keywords
    for start in status_starts:
        if normalized.startswith(start):
            # Check for status keywords
            status_keywords = (
                "citizen",
                "national",
                "resident",
                "passport",
                "nationality",
                "job offer",
                "job-offer",
                "employment",
                "work permit",
                "visa",
                "eu",
                "eea",
                "swiss",
                "non-eu",
                "third country",
            )
            if any(kw in normalized for kw in status_keywords):
                return True
            # Also match if it's a short personal statement (likely an answer)
            words = normalized.split()
            if len(words) <= 12:  # short answers like "I am an EU citizen"
                return True

    return False


def build_empty_result_guidance(query: str) -> ChatGuidance:
    """Return safe next steps without asking a model to invent facts or URLs."""
    # Skip guidance for follow-up answers (e.g., "I am an EU citizen...", "I have a job offer...")
    # These are specific queries that should go to RAG/LLM, not trigger generic guidance again.
    if _is_followup_answer(query):
        return {
            "reason": "followup_answer",
            "message": "",
            "question": "",
            "options": [],
            "references": [],
        }

    query = query.strip()[:1_800]
    normalized = query.casefold()
    if _contains_any(normalized, _SPAN_MARKERS) and _contains_any(normalized, _TAX_MARKERS):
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

    if _contains_any(normalized, _SPAN_MARKERS) and _contains_any(normalized, _IMMIGRATION_MARKERS):
        return {
            "reason": "national_law",
            "message": (
                "Spanish immigration and residency policy is primarily governed by national law "
                "(Ley de Extranjería), not EU regulations. The specific requirements depend on "
                "your citizenship, purpose of stay, and length of residence."
            ),
            "question": "Which aspect of Spanish immigration would you like to explore?",
            "options": [
                {
                    "label": "Work permits",
                    "action": "submit",
                    "query": "What are the work permit requirements for Spain?",
                },
                {
                    "label": "Student visas",
                    "action": "submit",
                    "query": "What are the student visa requirements for Spain?",
                },
                {
                    "label": "Family reunification",
                    "action": "submit",
                    "query": "How does family reunification work in Spain?",
                },
                {
                    "label": "EU citizen registration",
                    "action": "submit",
                    "query": "What are the registration requirements for EU citizens in Spain?",
                },
            ],
            "references": [],
        }

    if _contains_any(normalized, _SPAN_MARKERS) and _contains_any(
        normalized, _STUDENT_VISA_MARKERS
    ):
        return {
            "reason": "national_law",
            "message": (
                "Spanish student visa requirements are governed by national law. "
                "Non-EU students typically need a student visa (Visado de Estudiante) "
                "for stays over 90 days. Requirements include university admission, "
                "proof of financial means, and health insurance. "
                "EU/EEA/Swiss citizens only need to register after 3 months."
            ),
            "question": "Which aspect of studying in Spain would you like to explore?",
            "options": [
                {
                    "label": "Student visa requirements",
                    "action": "submit",
                    "query": "What are the student visa requirements for Spain?",
                },
                {
                    "label": "Erasmus+ program",
                    "action": "submit",
                    "query": "How does the Erasmus+ program work for studying in Spain?",
                },
                {
                    "label": "University admission",
                    "action": "submit",
                    "query": "What are the university admission requirements for Spain?",
                },
            ],
            "references": [
                {
                    "title": "Spanish Ministry of Universities",
                    "url": "https://www.universidades.gob.es/",
                }
            ],
        }

    if _contains_any(normalized, _SPAN_MARKERS) and _contains_any(normalized, _WORK_PERMIT_MARKERS):
        return {
            "reason": "national_law",
            "message": (
                "Spanish work permit requirements are governed by national law and depend on "
                "your citizenship, the type of work, and whether you have a job offer. "
                "EU/EEA/Swiss citizens have freedom of movement; non-EU citizens need a work permit."
            ),
            "question": "Which situation applies to you?",
            "options": [
                {
                    "label": "EU/EEA/Swiss citizen",
                    "action": "submit",
                    "query": "I am an EU, EEA, or Swiss citizen and want to work in Spain.",
                },
                {
                    "label": "Non-EU with job offer",
                    "action": "submit",
                    "query": "I am a non-EU citizen and already have a job offer in Spain.",
                },
                {
                    "label": "Non-EU without job offer",
                    "action": "submit",
                    "query": "I am a non-EU citizen and do not yet have a job offer in Spain.",
                },
            ],
            "references": [],
        }

    if _contains_any(normalized, _GERMANY_MARKERS) and _contains_any(
        normalized, _WORK_PERMIT_MARKERS
    ):
        return {
            "reason": "national_law",
            "message": (
                "I can help you understand the process based on EU freedom of movement rules "
                "and German implementation law. The applicable route depends on your "
                "citizenship and employment situation."
            ),
            "question": "Tell me which situation applies to you:",
            "options": [
                {
                    "label": "Add my status",
                    "action": "compose",
                    "prompt": (
                        "Describe your citizenship, where you currently live, whether you have "
                        "a German job offer, and the type of work or stay you plan."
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
            "I can answer this from general EU law knowledge, but I could not find specific "
            "documents in your uploaded files or the public corpus that directly answer it. "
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
