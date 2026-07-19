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
from app.core.sse import sse_frame
from app.db.d1_client import D1Client
from app.models.journey_classifier import JourneyClassification
from app.repositories.glossary_repo import GlossaryRepo
from app.services.journey_classifier import JourneyClassifierService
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
    progress = playbook_service.compute_progress(journey_type, journey_facts, journey_completed)

    # Resolve citizenship_group and jurisdiction for subsequent turns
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

    async def _wrapped_generator() -> AsyncGenerator[str, None]:
        # Emit journey_state_update on every turn (includes playbook progress and topic facts)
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
            yield sse_frame("journey_state_update", payload)
        elif body.journey_state is None or body.journey_state.journey_type is None:
            # No journey type detected — still emit facts with topic tracking
            nojourney_payload: dict[str, object] = {
                "journey_type": None,
                "facts": journey_facts,
            }
            yield sse_frame("journey_state_update", nojourney_payload)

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
            yield frame

    return _sse_response(_wrapped_generator(), request_id)
