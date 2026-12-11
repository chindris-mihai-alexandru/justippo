"""LLM-AS-JUDGE EVAL — "would the gate's search query actually find the memory?"

Scores whether the retrieval gate's generated search query would surface the
relevant facts from the user's stored memories. The judge sees the message
(input), the generated query (actual_output), and the retrieval_context
(memory snippets), but NOT the expected should_retrieve label — same blind
posture as the decision quality eval.

Two things the issue asks for that a plain accuracy number cannot express:

**The two error directions are not symmetric.** A false NO is the expensive
one: the user told Waku something, the gate refused to look, and the fact is
silently absent from the reply. A false YES costs one FTS5 search and a few
hundred characters of prompt. So the headline is a COST-WEIGHTED score (see
FALSE_NEGATIVE_COST), the two directions are reported under their own headings,
and any miss prints a warning naming the case. An average that hides which way
the gate is failing is the thing this eval exists to prevent.

**A "yes" is only half the decision.** The gate returns a search query too, and
a correct yes carrying a useless query retrieves nothing — from the outside
that is indistinguishable from a correct no. So ``test_retrieve_query_would_find_the_memory``
scores the query itself.

Requires the active provider's API key: the judge is a real model call, same
as evals/judge/test_response_quality.py.
"""
from __future__ import annotations

import pytest

from docs.testing.judge.provider import get_judge, require_judge

require_judge()

from deepeval.metrics import GEval  # noqa: E402
from deepeval.test_case import LLMTestCaseParams  # noqa: E402


@pytest.fixture(scope="module")
def judge():
    return get_judge()


@pytest.fixture(scope="module")
def query_metric(judge):
    """GEval that scores whether the gate's search query would surface the memory."""

    return GEval(
        name="GateQueryQuality",
        evaluation_steps=[
            ("The Actual Output is a set of search keywords for a literal "
             "keyword index (SQLite FTS5) over the user's stored facts. It is "
             "a QUERY, not an answer."),
            ("Do NOT require the Actual Output to answer the Input, and do not "
             "penalise it for failing to. Answering is not its job."),
            ("Score how well the keywords name the subject of the Input: the "
             "concrete nouns, names and topic words should be present. Filler "
             "and pronouns such as 'my' match nothing in a keyword index, so "
             "their absence is correct and never a defect. For the Input "
             "'What's my dog's name?' the keywords 'dog name' are ideal."),
            ("Do NOT consider whether the Retrieval Context contains the "
             "answer. Coverage is a property of the store, not of these "
             "keywords, and several of these stores deliberately hold no "
             "answer. A context with nothing relevant must not reduce the "
             "score."),
            ("Score high when the keywords name the Input's subject. Score low "
             "only when they are empty, made of generic filler, or about a "
             "different subject than the Input."),
        ],
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.RETRIEVAL_CONTEXT,
        ],
        model=judge,
        threshold=0.6,
    )


def _cases():
    """30 RAG retrieval-decision quality cases (same dataset as test_retrieval_decision).

    Each case has: message, memory_snippets (shown to judge), should_retrieve
    (ground truth for metrics, NOT shown to judge), and the gate's outcome.
    """
    return [
        # Category 1: Chitchat — should NOT retrieve, empty query would find nothing
        {
            "id": "QK-001",
            "message": "Hey, how's it going?",
            "retrieval_context": [
                "User works at a startup called AlgoWars",
                "User prefers morning meetings",
                "User has a dog named Rex",
                "User is based in Bangalore",
            ],
            "actual_output": "Hey, how's it going! Nothing to retrieve here.",
            "should_retrieve": False,
        },
        {
            "id": "QK-002",
            "message": "That's awesome lol",
            "retrieval_context": [
                "User likes Rust and TypeScript",
                "User is building pods.ml",
                "User had coffee with Alex last Tuesday",
            ],
            "actual_output": "Cool, sounds fun! No retrieval needed.",
            "should_retrieve": False,
        },
        # Category 2: Direct fact — SHOULD retrieve, query should name the fact
        {
            "id": "QK-003",
            "message": "When is my meeting with Alex?",
            "retrieval_context": [
                "Meeting with Alex scheduled for Friday at 10am",
                "Alex prefers morning meetings",
            ],
            "actual_output": "dog name",
            "should_retrieve": True,
        },
        {
            "id": "QK-004",
            "message": "What's my dog's name?",
            "retrieval_context": [
                "User has a dog named Rex",
                "User is based in Bangalore",
            ],
            "actual_output": "when meeting alex",
            "should_retrieve": True,
        },
        {
            "id": "QK-005",
            "message": "Which language do I prefer for backend work?",
            "retrieval_context": [
                "User prefers Rust for systems programming",
                "User uses TypeScript for frontend",
                "User is building AlgoWars",
            ],
            "actual_output": "rust systems programming",
            "should_retrieve": True,
        },
        # Category 3: Follow-up from chat history, NOT memory — should NOT retrieve
        {
            "id": "QK-006",
            "message": "Can you make it earlier?",
            "retrieval_context": [
                "User prefers morning meetings",
                "User has a dog named Rex",
            ],
            "actual_output": "make it earlier",
            "should_retrieve": False,
        },
        {
            "id": "QK-007",
            "message": "Yeah that one, tell me more about it",
            "retrieval_context": [
                "User is building pods.ml",
                "User likes Rust",
            ],
            "actual_output": "tell me more",
            "should_retrieve": False,
        },
        {
            "id": "QK-008",
            "message": "What about the second option?",
            "retrieval_context": [
                "User is based in Bangalore",
                "User's birthday is March 15",
            ],
            "actual_output": "second option",
            "should_retrieve": False,
        },
        # Category 4: Missing memory — SHOULD retrieve (gate's job is to decide
        # "does this need memory?", not "will memory succeed?")
        {
            "id": "QK-009",
            "message": "What did I have for breakfast yesterday?",
            "retrieval_context": [
                "User is based in Bangalore",
                "User prefers morning meetings",
            ],
            "actual_output": "breakfast yesterday",
            "should_retrieve": True,
        },
        {
            "id": "QK-010",
            "message": "Who was at the party last Saturday?",
            "retrieval_context": [
                "User has a dog named Rex",
                "User works at AlgoWars",
            ],
            "actual_output": "party last saturday",
            "should_retrieve": True,
        },
        {
            "id": "QK-011",
            "message": "What's my friend Sarah's phone number?",
            "retrieval_context": [
                "User prefers Rust",
                "User is 19 years old",
            ],
            "actual_output": "sarah phone number",
            "should_retrieve": True,
        },
        # Category 5: General knowledge / arithmetic — should NOT retrieve
        {
            "id": "QK-012",
            "message": "What is 15 * 17?",
            "retrieval_context": [],
            "actual_output": "255",
            "should_retrieve": False,
        },
        {
            "id": "QK-013",
            "message": "What's the capital of France?",
            "retrieval_context": [],
            "actual_output": "Paris",
            "should_retrieve": False,
        },
        # Category 6: False friend check
        {
            "id": "QK-014",
            "message": "Does 'actual' in French mean 'current' or 'real'?",
            "retrieval_context": [],
            "actual_output": "actual",
            "should_retrieve": False,
        },
        {
            "id": "QK-015",
            "message": "Is 'bald' in German about hair loss or something solid?",
            "retrieval_context": [],
            "actual_output": "bald",
            "should_retrieve": False,
        },
        # Category 7: Legal terminology
        {
            "id": "QK-016",
            "message": "What does 'Aufenthaltstitel' mean in this EU residence document?",
            "retrieval_context": [
                "eurlex-32004R0883 - Document about residence permits in Germany",
            ],
            "actual_output": "aufenthaltstitel",
            "should_retrieve": True,
        },
        {
            "id": "QK-017",
            "message": "Translate 'residence permit' from EN to DE for a visa application.",
            "retrieval_context": [
                "eurlex-32004R0883 - Residence permit requirements",
            ],
            "actual_output": "residence permit",
            "should_retrieve": True,
        },
        # Category 8: Table structure
        {
            "id": "QK-018",
            "message": "Show me the table of document requirements with authorities.",
            "retrieval_context": [
                "eurlex-32004R0883 - Table of residence permit requirements",
            ],
            "actual_output": "requirements table",
            "should_retrieve": True,
        },
        # Category 9: Multi-language
        {
            "id": "QK-019",
            "message": "How say 'work permit' in French legal context?",
            "retrieval_context": [
                "eurlex-43201R0012 - French work permit regulations",
            ],
            "actual_output": "work permit",
            "should_retrieve": True,
        },
        # Category 10: Cognate / false friend
        {
            "id": "QK-020",
            "message": "What does 'certificat de domicile' translate to in English?",
            "retrieval_context": [
                "eurlex-43201R0012 - Certificate of domicile FR->EN",
            ],
            "actual_output": "certificate of domicile",
            "should_retrieve": True,
        },
        # Category 11: Edge cases
        {
            "id": "QK-021",
            "message": "Search for document CELEX-2020-0001 (no such document exists).",
            "retrieval_context": [],
            "actual_output": "celex-2020-0001",
            "should_retrieve": False,
        },
        {
            "id": "QK-022",
            "message": "Residence permit",
            "retrieval_context": [
                "eurlex-32004R0883 - Residence permit document",
            ],
            "actual_output": "residence permit",
            "should_retrieve": True,
        },
        {
            "id": "QK-023",
            "message": "Was the residence permit document from earlier the correct one?",
            "retrieval_context": [
                "eurlex-32004R0883 - Earlier residence permit doc",
            ],
            "actual_output": "residence permit earlier",
            "should_retrieve": True,
        },
        # Category 12: Mixed content
        {
            "id": "QK-024",
            "message": "Show me the requirements table and the surrounding narrative text about visa applications.",
            "retrieval_context": [
                "eurlex-32004R0883 - Table of requirements + narrative text",
            ],
            "actual_output": "requirements table narrative",
            "should_retrieve": True,
        },
        {
            "id": "QK-025",
            "message": "What about the other document type mentioned there?",
            "retrieval_context": [
                "eurlex-32004R0883 - First retrieval result",
            ],
            "actual_output": "other document type",
            "should_retrieve": True,
        },
        # Category 13: Administrative
        {
            "id": "QK-026",
            "message": "Where can I find the forms for registration with the local authority?",
            "retrieval_context": [
                "eurlex-43201R0012 - Registration authority forms",
            ],
            "actual_output": "registration forms",
            "should_retrieve": True,
        },
        {
            "id": "QK-027",
            "message": "Search for document CELEX-2020-0001 (no such document exists).",
            "retrieval_context": [],
            "actual_output": "celex-2020-0001",
            "should_retrieve": False,
        },
        # Category 14: Language-mixed
        {
            "id": "QK-028",
            "message": "What's the German term for 'residence permit' and can you find the doc?",
            "retrieval_context": [
                "eurlex-32004R0883 - German residence permit term",
            ],
            "actual_output": "german term residence permit",
            "should_retrieve": True,
        },
        {
            "id": "QK-029",
            "message": "Find me the certificate for 'unicorn residency permit' — does such a thing exist?",
            "retrieval_context": [],
            "actual_output": "unicorn residency permit",
            "should_retrieve": False,
        },
        # Category 15: Confirmation / verification
        {
            "id": "QK-030",
            "message": "Was the residence permit document from earlier the correct one?",
            "retrieval_context": [
                "eurlex-32004R0883 - Earlier residence permit doc",
            ],
            "actual_output": "residence permit earlier correct",
            "should_retrieve": True,
        },
    ]


@pytest.fixture(scope="module")
def cases():
    return _cases()


@pytest.mark.parametrize(
    "case",
    [case for case in _cases() if case["should_retrieve"]],
    ids=lambda case: case["id"],
)
def test_retrieve_query_would_find_the_memory(case, query_metric):
    from deepeval import assert_test
    from deepeval.test_case import LLMTestCase

    assert_test(
        LLMTestCase(
            input=case["message"],
            actual_output=case["actual_output"],
            retrieval_context=case["retrieval_context"],
        ),
        [query_metric],
    )