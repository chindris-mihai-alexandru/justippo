# ADR-010: BAML as LLM Generation Interface

**Date:** 2026-06-12
**Status:** Accepted
**Deciders:** Mihai Chindriș (PO/Dev), AdaL (AI R&D)
**Depends on:** ADR-005 (Glossary), ADR-008 (AI Gateway — REM-8)

---

## Context

EvidenceEU has four backend LLM calls: OCR (Mistral/Tesseract), translation (CF Workers AI
m2m100-1.2b), Hindsight ingest (`aretain`), and Hindsight query (`arecall`). As established in
the [Toolstack Impact Analysis](../planning/toolstack-impact.md) §11.2, **none of these are
"prompt → typed-output generation" calls** — BAML (BoundaryML's typed prompting DSL) adds zero
value for OCR, translation, ingestion, or retrieval.

The trigger for adopting BAML is the **Domain Glossary Management** feature (ADR-005, #32).
This is the first feature that requires a **prompt → typed-output generation** call: given a
document text chunk and a source language, extract a structured list of legal terminology terms
with canonical EN/DE/FR translations and definitions.

BAML replaces three pieces of code we'd otherwise write by hand:
1. **Prompt construction** (Jinja templates with output-format injection)
2. **JSON output parsing** (OpenAI-compatible structured-output mode with schema enforcement)
3. **Retry/fallback** (BAML's built-in retry policy, error handling, and validation)

---

## Decision

**Adopt BAML for all generation calls, starting with glossary extraction.**

### Scope boundary

| Call Type | BAML? | Reason |
|-----------|-------|--------|
| Glossary extraction (`ExtractGlossaryTerms`) | ✅ **Yes** | prompt → `GlossaryTerm[]` typed output |
| Answer synthesis (RAG generation stub, #32) | ✅ **Future** | prompt + retrieved context → answer with citations |
| OCR (`Mistral OCR` / Tesseract) | ❌ No | Image→text pipeline, not generation |
| Translation (`m2m100-1.2b` via CF Workers AI) | ❌ No | Specialized model, not general LLM |
| Hindsight ingest (`aretain`) | ❌ No | "BAML does not make retrieval better" |
| Hindsight query (`arecall`) | ❌ No | Same — retrieval, not generation |

### Architecture

```
Document Text Chunk
       │
       ▼
GlossaryService.extract_terms(text, source_lang)
       │
       ├──► baml_setup.configure()          (once, at app startup)
       │       │
       │       └──► Inject env vars:
       │               BAML_GLOSSARY_BASE_URL = get_gateway_url("openai")
       │               BAML_GLOSSARY_API_KEY = CLOUDFLARE_API_TOKEN
       │               BAML_GLOSSARY_MODEL   = @cf/meta/llama-4-scout-...
       │
       ├──► baml_client.b.ExtractGlossaryTerms(text, source_lang)
       │       │
       │       ├── Renders Jinja prompt with ctx.output_format
       │       ├── POST https://gateway.ai.cloudflare.com/v1/{acct}/{gw}/openai/chat/completions
       │       ├── Parses JSON → GlossaryTerm[] (Pydantic v2, validated)
       │       └── Returns typed list or raises on validation failure
       │
       ▼
list[GlossaryTerm] → API endpoint / D1 storage (future)
```

### Named client: `CFGateway`

All LLM routing goes through **Cloudflare AI Gateway** (REM-8 rule). The `.baml` client
uses `env.` variables injected by `baml_setup.py` at import time:

```
client<llm> CFGateway {
  provider "openai"
  options {
    model env.BAML_GLOSSARY_MODEL
    api_key env.BAML_GLOSSARY_API_KEY
    base_url env.BAML_GLOSSARY_BASE_URL
    temperature 0.1
  }
}
```

The `openai` provider type works because CF AI Gateway proxies OpenAI-compatible APIs
(tested with Workers AI models).

### Default model

`@cf/meta/llama-4-scout-17b-16e-instruct` — free tier on CF Workers AI, strong
multilingual and structured-output capability. Overridable via `BAML_GLOSSARY_MODEL`
environment variable for future upgrades.

---

## Alternatives Considered

| Option | Verdict |
|--------|---------|
| **Hand-written JSON mode** | Already rejected in toolstack-impact.md §1.2. Would duplicate prompt construction, output parsing, retry logic, and Pydantic validation that BAML handles for free. Time cost: ~3-4 hours vs ~30 min with BAML. |
| **Instructor (jxnl/instructor)** | Strong alternative, but adds a dependency solely for structured output. BAML provides the same guarantee with a DSL that also generates typed clients AND tests. Instructor = library; BAML = language + compiler + client + tests. |
| **Pydantic AI (pydantic-ai)** | Newer entrant, less stable API. Does not generate typed clients from a DSL. |
| **LangChain output parser** | Removed from deps in Sprint 2 prune (unused). Adding it back just for one structured-output call would be regressive. |
| **AdalFlow** | Auto-optimization framework, not a typed-interface compiler. Defers per toolstack-impact §11.3. |

---

## Consequences

### Positive
- **Type safety**: `ExtractGlossaryTerms()` returns `list[GlossaryTerm]` with full Pydantic
  validation — no `dict[str, Any]` or manual JSON parsing.
- **REM-8 compliance**: All LLM calls route through CF AI Gateway via `baml_setup.py` injection.
- **Testable**: BAML's `test` blocks provide output-example tests; Python tests mock the `b`
  client for unit isolation.
- **Extensible**: Adding `GenerateAnswer` (RAG synthesis) = one `.baml` function + one service
  wrapper. No new parsing code.
- **Free model**: Default Llama-4-Scout is free on CF Workers AI — zero API cost for glossary
  extraction during development.

### Negative
- **New dependency**: `baml-py` (~2MB). Rust-compiled `baml-cli` binary for codegen.
- **Build overhead**: `baml-cli generate` must run after any `.baml` change. VSCode extension
  handles this automatically; CI will add a `baml-cli generate --check` step.
- **Single point of generation**: If the gateway is down, all generation calls fail. Mitigation:
  BAML's built-in retry policy + CF AI Gateway's caching.

### Risk: generated code in version control
`baml_client/` is auto-generated and committed (standard BAML practice). If generation and
source drift, tests will fail (the typed client won't match source). CI will enforce:
`baml-cli generate --check` to catch drift before merge.

---

## ADR-005 Integration

This ADR implements the **extraction layer** for ADR-005's glossary system. The pipeline:

1. **Extract** (this ADR): BAML → `GlossaryTerm[]` from document chunks
2. **Store** (future): `GlossaryService.insert_terms()` → D1 `glossaries` table (ADR-005 schema)
3. **Apply** (future): Inject glossary into BabelDOC translation API (ADR-005 §Decision 2)

No schema changes to ADR-005 — `GlossaryTerm` fields map 1:1 to the existing D1 columns.

---

## Appendix A: Workflow Split — AdalFlow ↔ BAML

**Date:** 2026-06-13
**Origin:** `experiments/adalflow/rag_recall_opt.py` (multilingual RAG recall prompt optimization)

**Decision:** Prompt optimization and type-safe execution are separate concerns handled by
separate tools with a one-way handoff.

| Concern | Tool | Where |
|---------|------|-------|
| **Prompt discovery** — experiment with wording, structure, and instruction ordering to maximize recall | **AdalFlow** (LLM-AutoDiff) | `experiments/adalflow/rag_recall_opt.py` — non-runtime, isolated |
| **Type-safe execution** — enforce typed output (answer string, source citations, language) from optimized prompts | **BAML** (typed DSL) | `backend/baml_src/` — will host `GenerateRAGAnswer()` function when RAG synthesis is adopted |

**Workflow:**
1. AdalFlow optimizes the RAG synthesis prompt on the multilingual eval set
   (`docs/testing/multilingual-recall.md`).
2. The optimized prompt is saved to `experiments/adalflow/optimized_prompt.json`.
3. When/if BAML is adopted for RAG synthesis (Sprint 2+), the optimized prompt text
   is copied into a new `.baml` function (`GenerateRAGAnswer`) under
   `backend/baml_src/`.
4. AdalFlow continues to own prompt iteration; BAML owns the runtime contract.

**Why not AdalFlow in production?**
AdalFlow is an optimization framework, not a typed-interface compiler. It generates
unstructured text, not validated Pydantic models. BAML provides compile-time type
safety for generation outputs — the right tool for production request paths.

---

**Co-Authored-By:** AdaL <adal@sylph.ai>
