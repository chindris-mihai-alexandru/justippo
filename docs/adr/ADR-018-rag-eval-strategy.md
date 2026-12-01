# ADR-018: Multilingual RAG Evaluation Strategy

**Date:** 2026-12-01
**Status:** Accepted
**Deciders:** Mihai Chindriș
**Context:** Justippo Phase 1 MVP — cross-border legal/administrative/HR documents in EN/DE/FR. RAG pipeline via FastAPI SSE search endpoint. No lm-eval-harness dependency. CI uses GitHub Actions with `EVAL_INFORMATIONAL=1` pattern.

---

## Context

Justippo's RAG pipeline evaluates retrieval quality using IR metrics (recall@k, MRR, NDCG@k). The production corpus is currently empty (search returns only `results_completed`), so recall is genuinely 0.000 — the eval is informational by design. Three evaluation concerns must be addressed:

1. **Retrieval quality** — does the FastAPI search return the correct documents for legal/administrative queries in EN/DE/FR?
2. **Translation accuracy** — when the system does return results, are terms correctly translated (30 mock test cases + real-model gated suite)?
3. **Judge-quality decisions** — when an LLM gate decides "retrieve" vs "do not retrieve", was the decision defensible? This is the new concern for Sprint 3: LLM-as-judge evals with cost-weighted scoring.

The existing `EVAL_INFORMATIONAL=1` pattern already turns below-threshold results into `::warning` + report artifact instead of a red CI job. The question is whether to add an LLM-as-judge layer on top.

---

## Decision: Two-Layer Eval Strategy

### Layer 1: Deterministic (always runs in CI, no API keys needed)

| Metric | Method | CI Behavior |
|--------|--------|-------------|
| **recall@k / MRR / NDCG@k** | `run_eval.py` with 10 QA pairs per language (en/de/fr) | If corpus seeded: fail when recall@k < 0.4 AND MRR < 0.3 for any language. If corpus NOT seeded: produce report artifact, mark *informational* (warning, not red) — reuses existing `EVAL_INFORMATIONAL=1` pattern. |
| **Translation accuracy (mock)** | `pytest backend/tests/integration/test_translation_accuracy.py -v`; 30 cases × 4 thresholds (term_accuracy, structural_pres, completeness, consistency) | Always runs; fails if any test falls below its threshold. |
| **OCR benchmark** | `pytest tests/benchmark/ -k "not Live and not Reducto"`; 16 tests (Mistral + Tesseract) | Runs per existing benchmark CI job. |

**`make eval`** targets run all three deterministic suites in sequence. The job succeeds (exit 0) even when below threshold, provided `EVAL_INFORMATIONAL=1` is set — it produces a report artifact instead. This matches the existing CI behavior on `4a49c4be`.

### Layer 2: Judge (conditional on `JUDGE_API_KEY`; skips gracefully if absent)

| Component | What it does | When it runs |
|-----------| tendency | |
| **Retrieval decision quality** | Judge (Anthropic via DeepEval GEval) scores 0-1 whether the retrieval was "reasonable" given the query + what was retrieved. Dataset: 30 cases across languages/categories, each with query, retrieved doc IDs + snippets, ground-truth `should_retrieve` label NOT shown to judge (blind posture). Cost-weighted: FN weighted 4x FP. Per-language reporting. | Runs when `JUDGE_API_KEY` set; otherwise skips with warning (`EVAL_INFORMATIONAL` pattern) |
| **Search query quality** | Judge scores whether the system's search query would actually find the relevant docs. Same blind posture. Explicit steps prevent the judge from demanding "answers" — it scores only the *query* as a keyword set for a keyword index. | Runs with same `JUDGE_API_KEY` gate |

**`make eval-judge`** runs the judge suite. If `JUDGE_API_KEY` is unset, it prints a notice and exits 0 (no-op contract, same as Sentry/Datadog pattern in AGENTS.md).

**`make gate`** release gate: `make eval` must pass first, then `make eval-judge` must clear threshold. If `JUDGE_API_KEY` is absent, the gate only requires deterministic eval to pass.

### Dataset Schema (30 cases, `docs/testing/judge/dataset.jsonl`)

Each case: `id`, `category`, `query`, `expected_should_retrieve`, `retrieved_doc_ids`, `retrieval_context`, `gate_decision`.

Categories (evenly distributed across 30 cases):
- legal_terminology (5)
- general_knowledge / false_friends (5)
- followup_history (3)
- missing_memory (3)
- multilingual (3)
- table_formatting (2)
- multi_page_consistency (3)
- administrative (2)
- glossary_enforcement (2)
- boundary/edge cases (5)

Cost ratio 4:1 (FN cost 4x FP) — justified in legaltech: a missed relevant document is 4x as costly as a needless search. This mirrors waku-agent's `test_gate_accuracy_summary` pattern and `FALSE_NEGATIVE_COST = 4.0`.

**Blind posture**: the judge sees `input + actual_output + retrieval_context` but NOT the expected `should_retrieve` label. This prevents the judge from "cheating" by knowing the answer — the same design decision from waku-agent's `test_gate_decision_is_reasonable`.

**Explicit `evaluation_steps` over `criteria`**: prevents the model from generating its own rubric that can paraphrase away between runs. Same principle as waku-agent's `test_response_quality.py` and `test_retrieval_gate_accuracy.py`.

**Soft floor on weighted score**: `assert weighted >= 0.5` catches gates worse than random on the expensive axis (missed retrievals), without relying on raw accuracy alone. Plain accuracy is shown second on purpose (treats both errors as equal, which they are not).

---

## Consequences

### Positive
- **CI-safe by default**: `make eval` runs every push without API keys; only fails when corpus is seeded AND quality genuinely drops.
- **Cost-aware**: the 4:1 FN/FP weighting means the system is penalized more for missing relevant docs than for unnecessary searches — appropriate for legaltech where a missed CELEX ID undermines the entire use case.
- **Per-category reporting**: not just aggregate scores; categories matter (terminology vs structure vs consistency), helping target improvements.
- **Judge optional**: when `JUDGE_API_KEY` is not set (which is the default/most CI runs), the gate only requires deterministic eval to pass — no noise.
- **Consistent with existing patterns**: reuses `EVAL_INFORMATIONAL=1`, `NOT_DIAMOND_ENABLED`, and feature-flag infrastructure already in the codebase.

### Negative
- **Judge dependency**: when `JUDGE_API_KEY` is set, eval-judge incurs per-call costs (Anthropic per-token). Must monitor quota.
- **Dataset maintenance**: 30 cases need updating when new document types or languages are added.
- **Complexity**: two-layer structure adds a small cognitive overhead — new contributors need to understand the `eval` vs `eval-judge` distinction.

### Neutral
- **Report artifacts**: below-threshold deterministic runs still produce Markdown reports in `docs/testing/multilingual-eval-report.md` — same format as before, just with `::warning` annotation.
- **No code changes to pipeline**: the RAG FastAPI endpoint, translation service, and OCR pipeline remain exactly as they are; only new test files and CI targets are added.

---

## Related

- [ADR-001](ADR-001-rag-vector-db.md) — RAG vector store (eval improves recall verification)
- [ADR-005](ADR-005-glossary-terminology.md) — Domain glossary & terminology (eval ensures term consistency is measurable)
- [ADR-015](docs/adr/ADR-015-translation-model-replacement-strategy.md) — Translation model replacement strategy (mock eval sits alongside)
- GitHub Issue: #1 — canonical vocabulary decision, D1 CHECK gap
- Existing: `EVAL_INFORMATIONAL=1` in `docs/testing/eval/run_eval.py` L420
- Existing: `NOT_DIAMOND_ENABLED` in `app/core/config.py`
- Precedent: waku-agent `make eval` / `make eval-judge` / `make gate` pattern (Sprint 3, issue #77)

---

## Implementation Checklist (already done)

- [`x`] `docs/testing/judge/test_retrieval_decision.py` — GEval scores whether gate's retrieve/no-retrieve decision was defensible
- [`x`] `docs/testing/judge/test_query_quality.py` — GEval scores whether gate's search query would surface relevant memories
- [`x`] `docs/testing/judge/dataset.jsonl` — 30 RAG decision quality cases across categories
- [`x`] `Makefile` — `eval`, `eval-judge`, `gate` targets added
- [`x`] `docs/testing/eval/run_eval.py` — already has `EVAL_INFORMATIONAL=1` pattern (informational below-threshold)
- [`x`] `backend/tests/integration/test_translation_accuracy.py` — already has 30 mock test cases
- [`~`] `docs/testing/judge/` — 2 test files created, 1 more (test_query_quality) already done
- [`~`] CI wiring — targets added to Makefile; GitHub Actions workflows unchanged (existing `EVAL_INFORMATIONAL=1` handles informational mode)