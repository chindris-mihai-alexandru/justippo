# Guided Journey Engine

Architecture and design for the EvidenceEU guided-process chat engine. This enables the chat interface to detect what the user wants to do, track their progress through a step-by-step workflow, and prevent repetition.

## Motivation

Users often come to EvidenceEU not just to ask a question but to accomplish a task: "I want to work in Germany," "How do I get a residence permit?" etc. A plain RAG chat answers the question but doesn't understand that the user's real need is a multi-step process. The guided journey engine builds this context gradually across turns.

## Steps

| Step | Name | Description | Status |
|------|------|-------------|--------|
| 1 | Structured ephemeral state + repetition detection | JourneyState type, useJourneyState hook, helpers for detecting repeated questions/actions/sources/facts (PR #250) | Done |
| 2 | Journey classifier service | Backend deterministic classifier that detects journey type, citizenship, and jurisdiction from first message (PR #252) | Done |
| 3 | Multi-turn step progression | Backend state machine that advances through journey steps; frontend presents different guidance based on current step | Pending |
| 4 | Citizen-specific playbooks | Different workflows for EU citizens vs non-EU, per journey type | Pending |

## Module Layout

```
backend/
  app/
    services/
      journey_classifier.py       <- NEW: JourneyClassifierService
    models/
      journey_classifier.py       <- NEW: Pydantic models
    api/v1/endpoints/
      chat.py                     <- MODIFIED: added journey_state_update SSE event
frontend/
  src/
    lib/
      journey-state.ts            <- Shared types (JourneyState, JourneyType, etc.)
    hooks/
      useJourneyState.ts          <- Hook for managing journey state
    api/
      journey-types.ts            <- TypeScript port of backend models
```

## Data Flow

```
User first message
  -> chat_stream() endpoint
  -> JourneyClassifierService.classify() (deterministic, no LLM)
  -> SSE event: journey_state_update (on first turn only)
  -> Browser receives event
  -> useJourneyState.updateFromResponse() updates in-memory state
  -> journey_type, citizenship_group, jurisdiction set for rest of conversation
```

## Journey Classifier

Deterministic keyword/regex classifier -- no LLM call, no network IO, no additional latency.

### Detection Methods

**Jurisdiction:** Regex-based mapping of country names and demonyms in English, German, and French to ISO 3166-1 alpha-2 codes.

**Journey type:** Keyword scoring matrix (matches are counted, highest score wins):

| Journey type | Trigger keywords |
|---|---|
| work_in_germany | work, job, employment, hired, Blue Card, employer, employed, Arbeiten, arbeiten, Job, Stelle, Arbeit |
| relocate_to_germany | relocate, move, residence permit, move to, settlement, Aufenthalt, Umzug, umziehen, permit |
| study_in_germany | study, student, university, studies, Ausbildung, Studium, Student |
| other | None of the above (default when no keyword matches) |

**Citizenship group:** Keyword-based:

| Group | Trigger keywords |
|---|---|
| eu_citizen | EU, European Union, EU-Burger, EU citizen, EU member state, European citizen |
| non_eu | non-EU, third-country, non-EU citizen, outside the EU, not EU |
| unknown | Neither detected |

**Confidence:**
- high: jurisdiction + journey type + citizenship all detected
- medium: jurisdiction + at least one of journey type/citizenship detected
- low: only jurisdiction detected, no other signals

## SSE Events

### journey_state_update (Step 2)

Emitted once on the first chat turn when a journey type is detected:

```
event: journey_state_update
data: {"journey_type": "work_in_germany", "citizenship_group": "eu_citizen", "jurisdiction": "DE", "current_step": null, "confidence": "high"}
```

Emitted before RAG results, only on the first turn (when incoming journey_state is null or its journey_type is null).

## Repetition Prevention (Step 1)

The JourneyState includes fields to prevent repeating the same question, action, source, or fact confirmation:

- `asked_questions`: questions the assistant has already asked
- `offered_actions`: actions already offered to the user
- `confirmed_facts`: facts the user has already confirmed
- `shown_sources`: references already presented

The four helpers (isQuestionRepeated, isActionOffered, isSourceShown, isFactConfirmed) check these lists before emitting new questions or actions.

## Multi-step Progression (Step 3, planned)

The current_step and completed_steps fields in JourneyState will be used to drive a state machine:

1. Each journey type has a playbook (ordered list of steps): e.g., work_in_germany: [check_permit_type, check_citizenship, check_qualifications, check_language]
2. When a step is completed (either automatically or by user confirmation), the backend advances current_step
3. Frontend renders different guidance/options based on current step

## Citizen-specific Playbooks (Step 4, planned)

Once citizenship and journey type are known, the backend can present a different set of steps and guidance:

- EU citizens: simpler process, show EU freedom of movement rights
- Non-EU: more steps, show visa/residence permit paths
- Unknown: ask clarifying question first

This enables the right-hand sidebar to dynamically offer relevant next actions depending on the user's journey context.

## Testing

- 15+ unit tests in backend/tests/unit/test_journey_classifier.py covering all JourneyType x CitizenshipGroup combinations
- Integration test verifying SSE stream contains journey_state_update on first turn
- Edge cases: empty message, jurisdiction-only, generic questions
</details>
</write>
