# Multilingual RAG Recall — Prompt Optimization Report

> **Date:** 2026-06-13
> **Experiment:** `experiments/adalflow/rag_recall_opt.py`
> **Seed Eval Set:** `docs/testing/multilingual-recall.md`
> **Optimizer:** AdalFlow LLM-AutoDiff (Textual Gradient Descent)
> **Status:** ⏳ Pending execution

---

## Summary

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| Recall (train, 14 samples) | _pending_ | — | — |
| Recall (test, 6 samples) | _pending_ | _pending_ | _pending_ |
| Training Steps | — | _pending_ | — |

---

## Initial Prompt (Before Optimization)

```
You are a multilingual RAG (Retrieval-Augmented Generation) system for
European Union legal and administrative documents.

Given a set of retrieved context passages and a user question:
1. Identify which passages are relevant to the question.
2. Synthesize a concise, accurate answer using ONLY information from the
   relevant passages.
3. Answer in the SAME LANGUAGE as the question.
4. Cite the specific passage(s) you used, using [Source] notation.
5. If no passage contains the answer, say "No relevant information found."
   Do not fabricate.

The context is provided below.
```

---

## Optimized Prompt (After Optimization)

> _Pending — run `python experiments/adalflow/rag_recall_opt.py` to generate._

```
_pending_
```

---

## Per-Language Breakdown

| Language | Samples | Before Recall | After Recall | Delta |
|----------|---------|---------------|--------------|-------|
| English (en) | 7 | _pending_ | _pending_ | _pending_ |
| German (de) | 6 | _pending_ | _pending_ | _pending_ |
| French (fr) | 7 | _pending_ | _pending_ | _pending_ |

---

## Training Configuration

| Parameter | Value |
|-----------|-------|
| Optimizer | AdalFlow `Trainer` with textual gradient descent |
| RAG Model | `@cf/meta/llama-4-scout-17b-16e-instruct` (free tier) |
| Text-Grad Model | `gpt-4o` |
| Max Steps | 12 |
| Training Split | 70/15/15 (14 train / 3 val / 3 test) |
| Retriever | Simulated (ground-truth + distractors, shuffled) |
| Eval Metric | Recall (substring match + 80% fuzzy word overlap) |
| LLM Routing | Cloudflare AI Gateway (REM-8 compliant) |

---

## Workflow Split (AdalFlow ↔ BAML)

Per [ADR-010](../adr/ADR-010-baml-llm-interface.md) (updated 2026-06-13):

- **AdalFlow** owns **prompt discovery** — experimenting with prompt
  wording, structure, and instruction ordering to maximize recall.
- **BAML** owns **type-safe execution** — once the prompt is optimized,
  it's embedded into a `.baml` function (`GenerateRAGAnswer`) which
  enforces typed output (answer string, source citations, language).

The optimized prompt text from this experiment is the candidate for
back-porting into `backend/baml_src/rag_answer.baml` if BAML is adopted
for RAG synthesis (pending ADR-010 expansion in Sprint 2).

---

## Reproducibility

```bash
# 1. Install experiment dependencies
pip install -r experiments/adalflow/requirements.txt

# 2. Set environment variables
export CLOUDFLARE_ACCOUNT_ID=<your-account-id>
export CLOUDFLARE_GATEWAY_ID=<your-gateway-id>
export CLOUDFLARE_API_TOKEN=<your-api-token>

# 3. Run optimization
cd experiments/adalflow
python rag_recall_opt.py --max-steps 12

# 4. Results saved to experiments/adalflow/optimized_prompt.json
```

---

## Notes

- The simulated retriever always returns the ground-truth passage (among
  distractors), so recall ceiling is 100%. The prompt optimization focuses
  on whether the LLM **attends to** the correct passage, not whether the
  retriever finds it.
- Future iterations should replace the simulated retriever with a real
  Hindsight `arecall()` call once the Hindsight server is deployed.
- If recall degrades after optimization, check whether the prompt became
  overfitted to the train set (14 samples is small). Increase the seed
  eval set before re-training.
