# SPDX-License-Identifier: AGPL-3.0-or-later
"""Stateless conversational RAG over the verified public corpus."""

from __future__ import annotations

import re
from collections.abc import AsyncGenerator
from typing import Literal

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

from app.api.v1.endpoints.search import _request_id, _sse_generator, _sse_response
from app.core.config import settings
from app.core.sse import sse_frame
from app.db.d1_client import D1Client
from app.integrations.llm.answer_generation import generate_greeting_stream
from app.models.journey_classifier import JourneyClassification
from app.models.journey_events import (
    ActionPlanEvent,
    ActionPlanStep,
    ClarificationOption,
    ClarificationQuestionEvent,
    DocumentChecklistEvent,
    DocumentItem,
    NextStepEvent,
    ProgressSummary,
)
from app.repositories.glossary_repo import GlossaryRepo
from app.repositories.memory_repository import MemoryRepository
from app.services.chat_guidance import build_empty_result_guidance
from app.services.journey_classifier import JourneyClassifierService
from app.services.journey_content import get_authority_info, get_step_documents
from app.services.journey_playbook import JourneyPlaybookService
from app.services.rag_service import HindsightRAGService
from app.services.session_topic import SessionTopicTracker

router = APIRouter()

_FOLLOW_UP_MARKERS = (
    "what documents",
    "which documents",
    "what do i need",
    "what should i do",
    "what next",
    "how do i",
    "how about",
    "does that",
    "is that",
    "can i",
    "and what",
)

_GREETING_WORDS = frozenset(
    {
        "hi",
        "hello",
        "hey",
        "greetings",
        "howdy",
        "sup",
        "yo",
    }
)

_GREETING_PHRASES = (
    "good morning",
    "good afternoon",
    "good evening",
    "good day",
    "what's up",
    "whats up",
    "nice to meet",
    "good to see",
    "just saying hi",
    "just hi",
)

_PROCEDURAL_QUERY_WORDS = frozenset(
    {
        "what",
        "why",
        "when",
        "where",
        "who",
        "which",
        "do",
        "does",
        "can",
        "could",
        "will",
        "would",
        "should",
    }
)

_LEGAL_KEYWORDS = frozenset(
    {
        "visa",
        "permit",
        "residence",
        "citizen",
        "passport",
        "immigration",
        "diploma",
        "degree",
        "tax",
        "insurance",
        "contract",
        "application",
        "registration",
        "certificate",
    }
)


def is_greeting(message: str) -> bool:
    """Detect if the message is purely a greeting or small talk.

    Heuristic: starts with a greeting word (or ``hell``-typo variant),
    ≤5 words, no question marks, no question words, no legal keywords.
    Multi-word greeting phrases bypass the question-word check.
    """
    text = message.strip().lower()
    if not text:
        return False

    words = text.split()
    if len(words) > 5:
        return False

    if "?" in text:
        return False

    # Known greeting phrases bypass further checks
    lowered = text
    for phrase in _GREETING_PHRASES:
        if lowered.startswith(phrase):
            return True

    first = words[0]
    if (
        first not in _GREETING_WORDS
        and not first.startswith("hell")
        and first not in ("how", "how's")
    ):
        return False

    return not (
        any(kw in words for kw in _LEGAL_KEYWORDS)
        or any(w in _PROCEDURAL_QUERY_WORDS for w in words[1:])
    )


class ChatTurn(BaseModel):
    """A bounded prior turn supplied from browser memory."""

    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2_000)

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("conversation content must not be blank")
        return normalized


class JourneyState(BaseModel):
    """Structured ephemeral journey state submitted with each request."""

    journey_type: str | None = None
    jurisdiction: str | None = None
    citizenship_group: str | None = None
    facts: dict[str, object] = Field(default_factory=dict)
    current_step: str | None = None
    completed_steps: list[str] = Field(default_factory=list)
    offered_actions: list[str] = Field(default_factory=list)
    asked_questions: list[str] = Field(default_factory=list)
    confirmed_facts: list[str] = Field(default_factory=list)
    shown_sources: list[str] = Field(default_factory=list)
    turn_count: int = Field(default=0, ge=0)


class ChatRequest(BaseModel):
    """A stateless chat request; conversation history is never persisted."""

    message: str = Field(min_length=1, max_length=2_000)
    language: Literal["en", "de", "fr"] = "en"
    history: list[ChatTurn] = Field(default_factory=list, max_length=6)
    top_k: int = Field(default=5, ge=1, le=10)
    journey_state: JourneyState | None = None

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("message must not be blank")
        return normalized


def build_contextual_retrieval_query(message: str, history: list[ChatTurn]) -> str:
    """Resolve follow-ups and clarification answers without an extra LLM call."""
    normalized = message.strip()
    lowered = normalized.lower()
    latest_assistant = next(
        (turn.content for turn in reversed(history) if turn.role == "assistant"),
        "",
    )
    is_follow_up = any(marker in lowered for marker in _FOLLOW_UP_MARKERS) or (
        bool(history) and history[-1].role == "assistant" and "?" in latest_assistant
    )
    if not is_follow_up:
        return normalized

    previous_question = next(
        (turn.content for turn in reversed(history) if turn.role == "user"),
        "",
    )
    if not previous_question:
        return normalized

    assistant_questions = re.findall(r"[^.!?\n]{1,500}\?", latest_assistant)
    clarification_question = assistant_questions[-1].strip() if assistant_questions else ""
    context = [f"Original user goal: {previous_question[:1_500]}"]
    if clarification_question:
        context.append(f"Assistant clarification: {clarification_question}")
    context.append(f"User answer or follow-up: {normalized}")
    return "\n".join(context)


@router.post(
    "/",
    response_class=StreamingResponse,
    responses={200: {"content": {"text/event-stream": {}}}},
)
async def chat_stream(request: Request, body: ChatRequest) -> StreamingResponse:
    """Stream grounded results, runtime model metadata, answer chunks, and `done`."""
    history = [turn.model_dump() for turn in body.history]

    # ── Greeting detection — bypass RAG entirely for greetings ───────────
    if not history and is_greeting(body.message):

        async def _greeting_only() -> AsyncGenerator[str, None]:
            yield sse_frame("results_complete", "[RESULTS_READY]")
            tokens: list[str] = []
            async for token in generate_greeting_stream(body.message):
                tokens.append(token)
                yield sse_frame("answer_chunk", {"text": token})
            if not tokens:
                yield sse_frame(
                    "answer_chunk",
                    {"text": "Hi there! How can I help you with EU documents today?"},
                )
            yield sse_frame("done", "[DONE]")

        return _sse_response(_greeting_only(), _request_id(request))

    # ── Session topic tracking (every turn) ──────────────────────────────
    is_first_turn_topic = body.journey_state is None or not body.journey_state.facts.get("topic")
    topic_tracker = SessionTopicTracker()
    facts = dict(body.journey_state.facts) if body.journey_state is not None else {}
    facts = topic_tracker.update_topic(body.message, facts, body.language, is_first_turn_topic)
    topic_query = topic_tracker.get_retrieval_context(body.message, facts)

    retrieval_query = build_contextual_retrieval_query(topic_query, body.history)
    rag = HindsightRAGService(glossary_repo=GlossaryRepo(D1Client.from_scope(request.scope)))
    request_id = _request_id(request)

    from app.integrations.posthog import capture_event  # noqa: PLC0415

    await capture_event(
        "chat_stream_started",
        distinct_id=getattr(request.state, "posthog_distinct_id", ""),
        properties={
            "language": body.language,
            "top_k": body.top_k,
            "history_length": len(body.history),
            "is_follow_up": bool(body.history),
        },
        session_id=getattr(request.state, "posthog_session_id", None),
    )

    # ── Cross-session memory (Linus five-layer pillar, DEC-0028) ──────────
    # Feature-flagged by SESSION_MEMORY_ENABLED. Creates/opens D1-backed
    # session, appends user message, stores investigation metadata.
    memory_repo: MemoryRepository | None = None
    session_id: str | None = None
    if settings.SESSION_MEMORY_ENABLED:
        memory_repo = MemoryRepository(D1Client.from_scope(request.scope))
        session_record = await memory_repo.create_session(
            language=body.language,
            journey_type=None,
        )
        if session_record is not None:
            session_id = session_record.id
            await memory_repo.append_message(
                session_id=session_id,
                role="user",
                content_summary=body.message[:500],
            )

    # ── Journey classification (first turn only) ────────────────────────────
    is_first_turn = body.journey_state is None or body.journey_state.journey_type is None
    classification: JourneyClassification | None = None
    if is_first_turn:
        classifier = JourneyClassifierService()
        classification = classifier.classify(body.message, body.language)

    # ── Journey playbook progression (every turn) ───────────────────────────
    playbook_service = JourneyPlaybookService()
    journey_type = (
        classification.journey_type
        if is_first_turn and classification is not None
        else body.journey_state.journey_type
        if body.journey_state is not None
        else None
    )
    journey_facts = facts  # Use topic-updated facts (includes topic tracking fields)
    journey_completed = (
        list(body.journey_state.completed_steps) if body.journey_state is not None else []
    )

    # Resolve citizenship_group before playbook (citizenship affects which steps are shown)
    initial_citizenship: str = "unknown"
    initial_jurisdiction: str | None = None
    initial_confidence: str = "low"
    if is_first_turn and classification is not None:
        initial_citizenship = classification.citizenship_group
        initial_jurisdiction = classification.jurisdiction
        initial_confidence = classification.confidence
    elif body.journey_state is not None:
        initial_citizenship = body.journey_state.citizenship_group or "unknown"
        initial_jurisdiction = body.journey_state.jurisdiction
        initial_confidence = "medium" if body.journey_state.citizenship_group else "low"

    progress = playbook_service.compute_progress(
        journey_type, journey_facts, journey_completed, initial_citizenship
    )

    # ── Structured journey events (every turn with a journey type) ────────
    # Human-readable metadata for each playbook step (country-agnostic)
    _STEP_LABELS: dict[str, str] = {
        "check_permit_type": "Work permit type",
        "check_citizenship": "Citizenship status",
        "check_qualifications": "Professional qualifications",
        "check_language": "Language requirements",
        "check_purpose": "Task details",
        "check_financial": "Financial means",
        "check_documents": "Required documents",
        "check_admission": "University admission",
        "check_health_insurance": "Health insurance",
        "check_authority": "Responsible office",
    }
    _STEP_DESCRIPTIONS: dict[str, str] = {
        "check_permit_type": "Confirm whether you have a job offer and what type of work you will do.",
        "check_citizenship": "Confirm your citizenship status — EU/EEA/Swiss or non-EU.",
        "check_qualifications": "Determine whether your professional qualifications need recognition.",
        "check_language": "Check whether you need to prove language proficiency.",
        "check_purpose": "Clarify what you need to do — this helps us find the right procedure.",
        "check_financial": "Confirm that you have sufficient financial means for your stay.",
        "check_documents": "Identify which documents you need to prepare for your application.",
        "check_admission": "Confirm that you have received an admission letter from a recognised institution.",
        "check_health_insurance": "Confirm that you have valid health insurance coverage.",
        "check_authority": "Identify which office or authority handles this procedure.",
    }
    # Clarification questions per step (asked when step is current and fact is missing)
    _STEP_CLARIFICATIONS: dict[str, ClarificationQuestionEvent] = {
        "check_permit_type": ClarificationQuestionEvent(
            question="Do you already have a job offer?",
            type="yes_no",
            options=[
                ClarificationOption(label="Yes, I have a job offer", value="yes"),
                ClarificationOption(label="No, not yet", value="no"),
            ],
        ),
        "check_citizenship": ClarificationQuestionEvent(
            question="What is your citizenship status?",
            type="multiple_choice",
            options=[
                ClarificationOption(label="EU/EEA/Swiss citizen", value="eu_citizen"),
                ClarificationOption(label="Non-EU citizen", value="non_eu"),
            ],
        ),
        "check_qualifications": ClarificationQuestionEvent(
            question="Is your profession regulated in your target country?",
            type="yes_no",
            options=[
                ClarificationOption(label="Yes, it is regulated", value="yes"),
                ClarificationOption(label="No, it is not regulated", value="no"),
            ],
        ),
        "check_language": ClarificationQuestionEvent(
            question="Do you have a language certificate for the local language?",
            type="yes_no",
            options=[
                ClarificationOption(label="Yes, I have a certificate", value="yes"),
                ClarificationOption(label="No, not yet", value="no"),
            ],
        ),
        "check_purpose": ClarificationQuestionEvent(
            question="What specific administrative task do you need help with?",
            type="free_text",
        ),
        "check_financial": ClarificationQuestionEvent(
            question="Can you demonstrate sufficient financial means for your stay?",
            type="yes_no",
            options=[
                ClarificationOption(label="Yes, I have sufficient funds", value="yes"),
                ClarificationOption(label="No, I need more information", value="no"),
            ],
        ),
        "check_documents": ClarificationQuestionEvent(
            question="Have you prepared the required documents?",
            type="yes_no",
            options=[
                ClarificationOption(label="Yes, I have them ready", value="yes"),
                ClarificationOption(label="No, what do I need?", value="no"),
            ],
        ),
        "check_admission": ClarificationQuestionEvent(
            question="Do you have an admission letter from a recognised university?",
            type="yes_no",
            options=[
                ClarificationOption(label="Yes, I have been admitted", value="yes"),
                ClarificationOption(label="No, I am still applying", value="no"),
            ],
        ),
        "check_health_insurance": ClarificationQuestionEvent(
            question="Do you have valid health insurance for your stay?",
            type="yes_no",
            options=[
                ClarificationOption(label="Yes, I have insurance", value="yes"),
                ClarificationOption(label="No, what do I need?", value="no"),
            ],
        ),
        "check_authority": ClarificationQuestionEvent(
            question="Do you know which office handles this procedure?",
            type="yes_no",
            options=[
                ClarificationOption(label="Yes, I know the office", value="yes"),
                ClarificationOption(label="No, please help me find it", value="no"),
            ],
        ),
    }
    # Documents that become relevant per step (country-agnostic)
    _STEP_DOCUMENTS: dict[str, list[DocumentItem]] = {
        "check_permit_type": [
            DocumentItem(
                name="Employment contract",
                description="Signed contract from your employer",
                required=True,
            ),
        ],
        "check_citizenship": [
            DocumentItem(
                name="Valid passport or identity card",
                description="Proof of nationality and identity",
                required=True,
            ),
        ],
        "check_qualifications": [
            DocumentItem(
                name="Diploma or degree certificate",
                description="Proof of your professional qualification",
                required=True,
            ),
            DocumentItem(
                name="Qualification recognition statement",
                description="Assessment from the competent authority (if regulated)",
                required=False,
            ),
        ],
        "check_language": [
            DocumentItem(
                name="Language certificate",
                description="Official certificate of local language proficiency",
                required=True,
            ),
        ],
        "check_purpose": [],
        "check_financial": [
            DocumentItem(
                name="Bank statements or blocked account",
                description="Proof of sufficient financial resources",
                required=True,
            ),
        ],
        "check_documents": [
            DocumentItem(
                name="Completed application forms",
                description="Official forms for your specific permit type",
                required=True,
            ),
            DocumentItem(
                name="Recent biometric photos",
                description="Passport-style photos meeting visa specifications",
                required=True,
            ),
        ],
        "check_admission": [
            DocumentItem(
                name="University admission letter",
                description="Official letter from a recognised institution",
                required=True,
            ),
        ],
        "check_health_insurance": [
            DocumentItem(
                name="Health insurance certificate",
                description="Proof of valid health insurance coverage",
                required=True,
            ),
        ],
        "check_authority": [],
    }

    def _build_next_step() -> NextStepEvent | None:
        if progress.current_step is None:
            return None
        step_id = progress.current_step
        label = _STEP_LABELS.get(step_id, step_id)
        description = _STEP_DESCRIPTIONS.get(step_id, "")
        playbook = playbook_service.get_playbook_steps(journey_type)
        return NextStepEvent(
            step=step_id,
            label=label,
            description=description,
            progress=ProgressSummary(
                completed=len(progress.completed_steps),
                total=len(playbook),
            ),
        )

    def _build_clarification() -> ClarificationQuestionEvent | None:
        if progress.current_step is None:
            return None
        return _STEP_CLARIFICATIONS.get(progress.current_step)

    def _build_document_checklist() -> DocumentChecklistEvent | None:
        if progress.current_step is None:
            return None
        # Use country-specific docs if available, otherwise generic defaults
        country_docs = get_step_documents(progress.current_step, initial_jurisdiction)
        docs = (
            country_docs
            if country_docs is not None
            else _STEP_DOCUMENTS.get(progress.current_step, [])
        )
        if not docs:
            return None
        return DocumentChecklistEvent(step=progress.current_step, documents=docs)

    def _build_action_plan() -> ActionPlanEvent | None:
        if journey_type is None:
            return None
        playbook = playbook_service.get_playbook_steps(journey_type)
        if not playbook:
            return None
        completed_set = set(progress.completed_steps)
        steps: list[ActionPlanStep] = []
        for i, step_id in enumerate(playbook):
            if step_id in completed_set:
                step_status: Literal["completed", "current", "pending"] = "completed"
            elif (progress.current_step is not None and step_id == progress.current_step) or i == 0:
                step_status = "current"
            else:
                step_status = "pending"
            label = _STEP_LABELS.get(step_id, step_id)
            steps.append(ActionPlanStep(label=label, status=step_status))
        return ActionPlanEvent(journey_type=journey_type, steps=steps)

    async def _wrapped_generator() -> AsyncGenerator[str, None]:
        # Pre-compute guidance — if a marker matches, we use curated answer
        # and skip RAG/LLM. But still emit journey events if journey_type detected.
        guidance_msg = build_empty_result_guidance(body.message)
        guidance_matched = guidance_msg["reason"] != "no_verified_source"

        # Emit journey events FIRST if journey_type detected (regardless of guidance)
        # This preserves the action plan sidebar for complex multi-step queries
        if journey_type is not None:
            payload: dict[str, object] = {
                "journey_type": journey_type,
                "citizenship_group": initial_citizenship,
                "jurisdiction": initial_jurisdiction,
                "current_step": progress.current_step,
                "completed_steps": progress.completed_steps,
                "facts": journey_facts,
                "confidence": initial_confidence,
            }
            authority = get_authority_info(initial_jurisdiction)
            if authority is not None:
                payload["authority"] = authority
            yield sse_frame("journey_state_update", payload)

            next_step = _build_next_step()
            if next_step is not None:
                yield sse_frame("next_step", next_step.model_dump())

            clarification = _build_clarification()
            if clarification is not None:
                yield sse_frame("clarification_question", clarification.model_dump())

            doc_checklist = _build_document_checklist()
            if doc_checklist is not None:
                yield sse_frame("document_checklist", doc_checklist.model_dump())

            action_plan = _build_action_plan()
            if action_plan is not None:
                yield sse_frame("action_plan", action_plan.model_dump())
        elif body.journey_state is None or body.journey_state.journey_type is None:
            nojourney_payload: dict[str, object] = {
                "journey_type": None,
                "facts": journey_facts,
            }
            yield sse_frame("journey_state_update", nojourney_payload)

        # If guidance matched, use curated answer — skip RAG + LLM entirely
        if guidance_matched:
            yield sse_frame("results_complete", "[RESULTS_READY]")
            yield sse_frame("guidance", guidance_msg)
            msg = guidance_msg["message"]
            for i in range(0, len(msg), 80):
                yield sse_frame("answer_chunk", {"text": msg[i : i + 80]})
            yield sse_frame("done", "[DONE]")
            return

        # Normal flow: RAG + LLM
        answer_parts: list[str] = []
        async for frame in _sse_generator(
            q=body.message,
            retrieval_q=retrieval_query,
            top_k=body.top_k,
            rag=rag,
            request=request,
            lang=body.language,
            conversation_history=history,
            guidance=True,
            emit_model=True,
            request_id=request_id,
        ):
            if frame.startswith("event: answer_chunk"):
                import json as _json  # noqa: PLC0415

                try:
                    data_line = [line for line in frame.splitlines() if line.startswith("data: ")][
                        0
                    ]
                    payload = _json.loads(data_line[6:])
                    answer_parts.append(str(payload.get("text", "")))
                except (IndexError, _json.JSONDecodeError):
                    pass
            yield frame

        if memory_repo is not None and session_id is not None and answer_parts:
            full_answer = "".join(answer_parts)
            await memory_repo.append_message(
                session_id=session_id,
                role="assistant",
                content_summary=full_answer[:500],
                has_citations=True,
                grounding_verdict=None,
            )

    return _sse_response(_wrapped_generator(), request_id)
