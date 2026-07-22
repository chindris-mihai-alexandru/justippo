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

    # ── SPECIFIC GUIDANCE FOR OPTION SELECTIONS (checked BEFORE generic markers) ──
    # These handle clicks on guidance options to provide SPECIFIC advice, not generic overview.
    # Checked BEFORE generic markers to prevent loops when user clicks an option.
    if "i am an eu, eea, or swiss citizen and want to work in germany" in normalized:
        return _germany_eu_citizen_guidance()
    if "i am a non-eu citizen and already have a job offer in germany" in normalized:
        return _germany_non_eu_job_offer_guidance()
    if "i am a non-eu citizen and do not yet have a job offer in germany" in normalized:
        return _germany_non_eu_no_job_guidance()

    # Spain work permit specific paths
    if "i am an eu, eea, or swiss citizen and want to work in spain" in normalized:
        return _spain_eu_citizen_guidance()
    if "i am a non-eu citizen and already have a job offer in spain" in normalized:
        return _spain_non_eu_job_offer_guidance()
    if "i am a non-eu citizen and do not yet have a job offer in spain" in normalized:
        return _spain_non_eu_no_job_guidance()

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


# ── SPECIFIC GUIDANCE FOR OPTION SELECTIONS (prevents loops) ─────────────────────


def _germany_eu_citizen_guidance() -> ChatGuidance:
    return {
        "reason": "national_law",
        "message": (
            "As an EU/EEA/Swiss citizen, you have freedom of movement to work in Germany "
            "without a work permit. You only need to register your address (Anmeldung) at "
            "the local registration office (Bürgeramt) within 14 days of moving in. "
            "You may also need a registration certificate (Anmeldebescheinigung) for opening "
            "a bank account, getting a phone contract, or dealing with authorities. "
            "No residence permit or work visa is required. Your family members (even if "
            "non-EU) also get derived freedom of movement rights."
        ),
        "question": "What would you like to know next?",
        "options": [
            {
                "label": "Address registration (Anmeldung)",
                "action": "submit",
                "query": "How do I register my address in Germany as an EU citizen?",
            },
            {
                "label": "Family reunification for EU citizens",
                "action": "submit",
                "query": "How does family reunification work for EU citizens in Germany?",
            },
            {
                "label": "Social security & health insurance",
                "action": "submit",
                "query": "How does health insurance work for EU citizens working in Germany?",
            },
        ],
        "references": [
            {
                "title": "Federal Ministry of the Interior — Freedom of movement",
                "url": "https://www.bmi.bund.de/EN/topics/migration/freedom-of-movement/freedom-of-movement-node.html",
            },
        ],
    }


def _germany_non_eu_job_offer_guidance() -> ChatGuidance:
    return {
        "reason": "national_law",
        "message": (
            "With a concrete job offer from a German employer, you need a residence title "
            "for employment. The main paths are: (1) EU Blue Card — for university graduates "
            "with a job offer meeting the salary threshold (€45,300 in 2024, €41,041.80 for "
            "shortage occupations like IT, engineering, healthcare); (2) Skilled worker "
            "residence permit (§18b AufenthG) — for qualified professionals with recognized "
            "qualifications; (3) ICT Card — for intra-corporate transfers. Your employer "
            "must confirm the job offer. Labour market test is waived for Blue Card and "
            "shortage occupations. Processing typically takes 4–8 weeks."
        ),
        "question": "Which permit type fits your situation?",
        "options": [
            {
                "label": "EU Blue Card",
                "action": "submit",
                "query": "What are the EU Blue Card requirements for Germany?",
            },
            {
                "label": "Skilled worker permit (§18b)",
                "action": "submit",
                "query": "What are the requirements for the German skilled worker residence permit?",
            },
            {
                "label": "Qualification recognition",
                "action": "submit",
                "query": "How do I get my qualifications recognized for working in Germany?",
            },
        ],
        "references": [
            {
                "title": "Federal Office for Migration and Refugees — Skilled Immigration",
                "url": "https://www.bamf.de/EN/Service/ServiceCenter/skilled-immigration/skilled-immigration-node.html",
            },
        ],
    }


def _germany_non_eu_no_job_guidance() -> ChatGuidance:
    return {
        "reason": "national_law",
        "message": (
            "Without a job offer, options include: (1) Job-seeker visa (§20 AufenthG) — if you "
            "have a recognized university degree and sufficient funds (~€1,027/month in 2024) "
            "to support yourself for up to 6 months while searching for work; (2) Vocational "
            "training permit — if you have a recognized vocational qualification and a training "
            "contract; (3) Self-employment residence permit (§21 AufenthG) — if your business "
            "benefits the German economy and you have a viable business plan; (4) Opportunity "
            "card (Chancenkarte) — new points-based system for skilled workers without job offer "
            "who meet criteria (qualification, language, age, work experience)."
        ),
        "question": "Which path interests you?",
        "options": [
            {
                "label": "Job-seeker visa (§20)",
                "action": "submit",
                "query": "What are the requirements for the German job-seeker visa?",
            },
            {
                "label": "Opportunity card (Chancenkarte)",
                "action": "submit",
                "query": "What are the requirements for Germany's opportunity card?",
            },
            {
                "label": "Self-employment permit",
                "action": "submit",
                "query": "What are the requirements for a self-employment residence permit in Germany?",
            },
            {
                "label": "Vocational training",
                "action": "submit",
                "query": "Can I come to Germany for vocational training as a non-EU citizen?",
            },
        ],
        "references": [
            {
                "title": "Federal Foreign Office — Job-seeker visa",
                "url": "https://www.auswaertiges-amt.de/en/visa-service/231198",
            },
        ],
    }


def _spain_eu_citizen_guidance() -> ChatGuidance:
    return {
        "reason": "national_law",
        "message": (
            "As an EU/EEA/Swiss citizen, you have the right to work in Spain without a "
            "work permit. You must register as a resident (Certificado de Registro de "
            "Ciudadano de la UE) at the Foreigners' Office (Oficina de Extranjería) or "
            "police station within 3 months of arrival if staying longer than 3 months. "
            "You'll need your passport/ID, proof of employment/self-employment, health "
            "insurance, and proof of sufficient resources. You'll also need a NIE (Número "
            "de Identidad de Extranjero) for tax and administrative purposes."
        ),
        "question": "What would you like to know next?",
        "options": [
            {
                "label": "EU citizen registration in Spain",
                "action": "submit",
                "query": "How do I register as an EU citizen in Spain?",
            },
            {
                "label": "NIE application",
                "action": "submit",
                "query": "How do I apply for a NIE number in Spain?",
            },
            {
                "label": "Health insurance requirements",
                "action": "submit",
                "query": "What health insurance do EU citizens need in Spain?",
            },
        ],
        "references": [
            {
                "title": "Spanish Ministry of Inclusion — EU citizen registration",
                "url": "https://www.inclusion.gob.es/extranjeria/ciudadanos-ue.htm",
            },
        ],
    }


def _spain_non_eu_job_offer_guidance() -> ChatGuidance:
    return {
        "reason": "national_law",
        "message": (
            "With a job offer, your employer must apply for a work authorization "
            "(Autorización de Trabajo y Residencia) at the Foreigners' Office. The main "
            "types: (1) General regime — employer must prove no suitable EU candidate "
            "(labour market test), waived for shortage occupations on the national "
            "catalogue; (2) Highly qualified professionals — simplified process for "
            "university graduates with job offers matching their qualifications; "
            "(3) EU Blue Card — for graduates with salary ≥€33,908/year (2024); "
            "(4) Seasonal work — for temporary agricultural/tourism jobs. Processing "
            "takes 1–3 months. Once approved, you apply for the visa at the Spanish "
            "consulate in your country."
        ),
        "question": "Which permit type applies to you?",
        "options": [
            {
                "label": "EU Blue Card (Spain)",
                "action": "submit",
                "query": "What are the EU Blue Card requirements for Spain?",
            },
            {
                "label": "Highly qualified professional",
                "action": "submit",
                "query": "What are the requirements for the highly qualified professional permit in Spain?",
            },
            {
                "label": "Shortage occupations list",
                "action": "submit",
                "query": "Which occupations are on Spain's shortage occupation list?",
            },
        ],
        "references": [
            {
                "title": "Spanish Ministry of Inclusion — Work permits",
                "url": "https://www.inclusion.gob.es/extranjeria/trabajo-por-cuenta-ajena.htm",
            },
        ],
    }


def _spain_non_eu_no_job_guidance() -> ChatGuidance:
    return {
        "reason": "national_law",
        "message": (
            "Without a job offer, options include: (1) Student visa — if admitted to a "
            "Spanish university; allows part-time work (up to 30 hrs/week); (2) "
            "Non-lucrative residence visa — for those with sufficient passive income "
            "(~€28,800/year in 2024) who won't work in Spain; (3) Entrepreneur/self-employed "
            "visa — requires viable business plan, investment, and job creation; "
            "(4) Family reunification — if you have a family member legally resident in "
            "Spain; (5) Digital nomad visa — new 2023 law allows remote work for foreign "
            "employers if you meet income requirements (~€2,646/month)."
        ),
        "question": "Which option matches your situation?",
        "options": [
            {
                "label": "Student visa",
                "action": "submit",
                "query": "What are the student visa requirements for Spain?",
            },
            {
                "label": "Non-lucrative residence visa",
                "action": "submit",
                "query": "What are the requirements for Spain's non-lucrative residence visa?",
            },
            {
                "label": "Digital nomad visa",
                "action": "submit",
                "query": "What are the requirements for Spain's digital nomad visa?",
            },
            {
                "label": "Entrepreneur visa",
                "action": "submit",
                "query": "What are the requirements for Spain's entrepreneur visa?",
            },
        ],
        "references": [
            {
                "title": "Spanish Ministry of Inclusion — Visas",
                "url": "https://www.inclusion.gob.es/extranjeria/visados.htm",
            },
        ],
    }
