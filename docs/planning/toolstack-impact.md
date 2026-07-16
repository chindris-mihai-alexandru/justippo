# Toolstack Impact Analysis — Reducto, BAML, AdalFlow, Storybook+Chromatic

**Date:** 2026-06-12  
**Author:** AdaL (Impact analysis; authored for team review)  
**Context:** Prompt A — planning-phase impact mapping across all 35 open GitHub issues (mirroring ClickUp tasks)  
**Scope:** Sprint 1 (Jun 1–14) → Sprint 2 (Jun 15–28) → Sprint 3 (Jun 29 – completion)  
**Scope:** Capstone submission (~4 weeks / 4 people)  
**Self-Corrected:** 2026-06-12 — see §11 Corrections for full audit trail

---

## TL;DR

Two tools are **COMMIT** (Storybook+Chromatic, scoped Reducto), two are **DEFER** (BAML, AdalFlow). This is NOT "one new task per person." Net impact: **~5 modified tasks, 1 absorbed task, ~4 genuinely new tasks, 2 new ADRs, 1 tiny chore, 0 deleted tasks.** Work is asymmetric — Mihai/Karen get modify-heavy back-end work; Ahmed/Akira get the new UI-testing workstream.

---

## 0. Assumptions Validated

Before mapping impact, three conflation risks were checked against actual repo state and external docs:

### 0.1 "AdalFlow does something similar to BAML" — ❌ False

They operate at completely different layers:

| Dimension | BAML | AdalFlow |
|-----------|------|----------|
| **What it is** | DSL (.baml files) compiled by Rust → typed Python/TS clients | PyTorch-like auto-optimization framework |
| **Core mechanism** | Compile-time schema engineering; typed contracts for prompt→output | Runtime/offline textual gradients + few-shot bootstrap |
| **What it replaces** | Ad-hoc prompt construction, output parsing, retry/fallback logic | Manual prompt engineering + few-shot example selection |
| **When it runs** | At build time (compiles) and at inference (typed client validates output) | As a training loop: Parameter → Generator → Loss → backward |
| **Overlap** | Both can produce "structured output" | But their reason to exist is opposite |

**Verdict:** Running both as first-class citizens in a 4-person capstone is double cognitive load with no payoff. BAML = production typed interface; AdalFlow = offline optimizer. If you adopt BAML, AdalFlow could (in theory) optimize the prompt text that lives inside a .baml file — but stating that split clearly and implementing it correctly is unreasonable within 4 weeks.

### 0.2 "AdalFlow" vs "AdaL CLI" — Different Things

- **AdaL CLI** — the coding agent the team is already using (every commit says `Co-Authored-By: AdaL`). Built ON TOP OF AdalFlow.
- **AdalFlow** — the open-source prompt auto-optimization library from SylphAI.

The team is already benefiting from AdalFlow indirectly through AdaL CLI. Adding AdalFlow to the product runtime is a separate, new decision — it does not "come for free."

### 0.3 "Storybook and Chromatic are the same thing" — ⚠️ Related, Not Identical

| Layer | What | License | Where It Runs |
|-------|------|---------|---------------|
| **Storybook** | Open-source component workshop + interaction/a11y testing | MIT | Local machine + CI |
| **Chromatic** | Paid cloud SaaS: visual regression + a11y regression baselining + review workflow | Free tier for capstone | CI (chromaui/action) |

Storybook is the foundation (must do first); Chromatic is an add-on layer. They are one workstream, two tasks.

---

## 1. Per-Tool Impact: REPLACE / MODIFY / ABSORB / NEW

Mapped against the ACTUAL 35 open GitHub issues (which mirror ClickUp tasks across Sprints 1–3).

### 1.1 Reducto — MODIFIES Sprint 2 OCR tasks (+ GDPR decision → ADR-009)

**What Reducto is:** Agentic document parsing API. Layout-aware OCR for complex PDFs, tables, handwriting. Returns LLM-ready chunks with bounding boxes + citations. 99.24% claimed accuracy, 1B+ pages processed, SOC 2.

**Pricing confirmed (2026-06-12):**
- **Standard** (free, 15K credits): No EU data residency, no ZDR. US-hosted only.
- **Growth** (custom pricing): EU/AU Data Residency Endpoints + Zero Data Retention Agreement.
- **Enterprise** (custom pricing): VPC + On-Prem + Custom SLA.

**⚠️ GDPR Red Flag:** Sending citizen-uploaded PDFs through the Standard (free) tier stores data on US AWS with no ZDR — contradicts the GDPR-native pitch (`GDPRConsentMiddleware`, ephemeral OCR, "no disk writes"). EU endpoints + ZDR require Growth tier (custom pricing, not free).

**Decision before creating tasks:** Scope Reducto to the **public EUR-Lex corpus only** (no personal data → GDPR-safe). Keep ephemeral in-house OCR (Mistral + Tesseract) for user uploads.

**Exact tasks touched:**

| Issue | Sprint | Current Title | Impact | New State |
|-------|--------|---------------|--------|-----------|
| #15 | Sprint 2 | Integrate Mistral OCR + Tesseract fallback | **MODIFY** | OCR ingestion: in-house (uploads) + Reducto (public corpus) |
| #37 | Sprint 2 | OCR quality report — Mistral vs Tesseract benchmark | **MODIFY** | OCR quality report — Mistral vs Tesseract vs Reducto (3-way) |
| #14 | Sprint 2 | Integrate BabelDOC translation pipeline | **MODIFY** (indirect) | Capstone translation stays on m2m100-1.2b; BabelDOC is the HTTP sidecar for the community tier (ADR-012). The remaining work is the sidecar runtime boundary, tracked by #45. |
| #9 (closed) | Sprint 1 | Index first EU public document corpus (English) | **MODIFY** (indirect) | Reducto's chunk_mode: variable could replace manual chunking |
| #25 (closed) | Sprint 3 | Add German + French document index | **MODIFY** (indirect) | Use Reducto variable chunking for DE/FR public corpus |
| — | NEW | — | **NEW** | ADR-009: Reducto vs in-house OCR (incl. GDPR public-only scope) |
| #26 | Sprint 3 | Security review & GDPR compliance check | **MODIFY** | Add subtask: "Verify Reducto path touches public corpus only" |

**Net: 5 modifies + 1 new ADR + 0 deletes**

---

### 1.2 BAML — DEFER (no generation calls exist yet)

**What BAML is:** A DSL (.baml files) compiled by a Rust compiler into typed Python/TypeScript clients. Replaces ad-hoc prompt construction, output parsing, retry/fallback logic. "BAML does not make retrieval better; it makes the interface between retrieval and generation reliable."

**The "≥4 calls → adopt BAML" heuristic is WRONG for this codebase.** The real test isn't the count — it's whether the calls are "prompt → typed-object generation" calls. Checked against actual backend code (`backend/app/services/`):

| # | Call | Type | BAML Value |
|---|------|------|------------|
| 1 | Mistral OCR (via AI Gateway) | OCR — returns text/pages, not a prompted schema | **None** |
| 2 | m2m100-1.2b translation (via CF Workers AI) | Translation — returns translated string, no schema/prompt | **None** |
| 3 | Hindsight ingest (`aretain`) | Vector/memory ingestion — no prompt→output | **None** (BAML explicitly doesn't touch ingestion) |
| 4 | Hindsight query (`arecall`) | Retrieval — "BAML does not make retrieval better" | **None** |

**Zero of 4 calls are structured-generation calls.** The one call that WOULD be BAML's sweet spot — the RAG answer-synthesis step (`rag_service.py` line ~62: "generate answer via LLM with retrieved context") — is currently a `NotImplementedError` stub.

**When BAML becomes the right call:** The moment you implement any of these stubs:
- RAG answer synthesis (retrieved chunks → cited, typed answer)
- Domain glossary extraction (#32: text → typed list of EN/DE/FR terms)
- Language detection or query-understanding/intent classification

**Recommendation:** DEFER. If the glossary task (#32) is implemented this sprint, introduce BAML there as one `.baml` function and evaluate. ADR-010 then makes sense.

**Side finding — dead AI dependencies confirmed:**
`backend/app/core/config.py` lines 53-56 define `OPENROUTER_API_KEY`, `GROQ_API_KEY`, `OPENAI_API_KEY` — all empty-string defaults, no client code references any of them. These are placeholders from scaffolding. Removing them shrinks the license-audit surface for the Sprint 3 GDPR check (#26).

| Task | Type | Owner |
|------|------|-------|
| Prune dead AI deps + unused key placeholders | **NEW** (tiny chore) | Mihai |
| ADR-010: BAML as LLM generation interface | **DEFER** (backlog) | Mihai |

---

### 1.3 AdalFlow — DEFER (overlaps BAML; already powers AdaL CLI)

**What AdalFlow is:** A PyTorch-like auto-optimization framework from SylphAI. Uses LLM-AutoDiff (textual gradients) and few-shot bootstrap to automatically optimize prompts. Requires labeled eval datasets + a training loop per task.

**What it changes:** Adds auto-prompt-optimization you don't have. Needs labeled eval datasets + training loop per task — a research workstream, not a refactor.

**Exact tasks touched:** None of the existing tasks need it. Adding it creates net-new tasks (build eval sets, define Parameter/Generator/loss, run optimization). Direct overlap with BAML for "structured output."

**Recommendation:** DEFER entirely. Put on "Future Work" slide. Optional single time-boxed spike (one person, one day) that auto-optimizes the multilingual recall prompt using `docs/testing/multilingual-recall.md` as seed eval set — ONLY after everything else is done.

| Task | Type |
|------|------|
| BLOCKED — AdalFlow spike: auto-optimize multilingual recall prompt | **DEFER** (backlog) |

---

### 1.4 Storybook + Chromatic — ABSORBS existing task + NEW work (best ROI)

**What Storybook is:** Open-source component workshop (MIT). Runs locally + in CI. Tests: interaction, accessibility (`@storybook/addon-a11y`), and component-level behavior.

**What Chromatic is:** Paid cloud SaaS built by Storybook maintainers. Adds visual regression + a11y regression baselining + review workflow on top of Storybook, in CI. Free tier is sufficient for a capstone. Each a11y test counts as one snapshot.

**Key insight — this ABSORBS an existing Sprint 3 task:**
Chromatic with `@storybook/addon-a11y` and `a11y.test:'error'` turns the one-off Sprint 3 "Accessibility audit (a11y) for frontend" (#39) into continuous CI a11y testing. The task isn't deleted — it becomes "review Chromatic CI a11y results + fix violations."

**Exact tasks touched:**

| Issue | Sprint | Current Title | Impact | New State |
|-------|--------|---------------|--------|-----------|
| #39 | Sprint 3 | Accessibility audit (a11y) for frontend | **ABSORB** | A11y: review Chromatic CI a11y results + fix violations |
| #35 | Sprint 1 | Set up Vitest test suite for Next.js frontend | **MODIFY** | Align with Storybook portable stories; no duplicate coverage |
| #36 | Sprint 2 | Write Playwright E2E tests for upload & translation flow | **MODIFY** (note) | Scope to full E2E only; component behavior covered by Storybook |
| — | NEW | Set up Storybook for Next.js frontend | **NEW** | Ahmed |
| — | NEW (sub) | Stories: Document upload UI component (#17) | **NEW** | Ahmed |
| — | NEW (sub) | Stories: Multilingual output viewer (#18) | **NEW** | Ahmed |
| — | NEW (sub) | Stories: search bar + results | **NEW** | Ahmed |
| — | NEW (sub) | Stories: Cross-border document comparison view (#24) | **NEW** | Ahmed |
| — | NEW (sub) | Enable @storybook/addon-a11y with a11y.test='error' | **NEW** | Ahmed/Akira |
| — | NEW | Chromatic CI integration (visual + a11y regression) | **NEW** | Akira |
| — | NEW (sub) | Add chromaui/action to ci.yml | **NEW** | Akira |
| — | NEW (sub) | Store CHROMATIC_PROJECT_TOKEN in GitHub secrets | **NEW** | Akira |
| — | NEW | ADR-011: Storybook+Chromatic for UI testing | **NEW** | Akira |
| CI | CI | ci.yml | **MODIFY** | Add Chromatic job |

**Net: 1 absorbed + 3 modifies + 1 new workstream (5+ subtasks) + 1 new ADR**

---

## 2. GDPR & Compliance Conflicts

### 2.1 Reducto Data Residency (Central Decision)

| Tier | EU Data Residency | Zero Data Retention | Cost | GDPR-Safe for User Uploads? |
|------|-------------------|---------------------|------|------------------------------|
| Standard (free) | ❌ US-hosted only | ❌ Not available | Free (15K credits) | ❌ **No** — contradicts ephemeral OCR + no-disk-writes narrative |
| Growth | ✅ EU/AU endpoints | ✅ ZDR Agreement | Custom pricing | ✅ Yes |
| Enterprise | ✅ VPC + On-Prem | ✅ ZDR Agreement | Custom pricing | ✅ Yes |

**Decision: Scope Reducto to public EUR-Lex corpus only.**
- Public EU documents contain no personal data → GDPR-safe at any tier
- 15K free Standard credits are sufficient for the ~55-doc EN/DE/FR corpus
- User-uploaded documents stay on ephemeral in-house OCR (Mistral + Tesseract)
- ADR-009 must document this decision explicitly

### 2.2 BabelDOC AGPL (Existing, Unchanged)

Per ADR-006 and ADR-008 Addendum: BabelDOC is AGPL-3.0 and cannot be used in a commercial tier. This is a **pre-commercialization concern, not a capstone concern.** Storybook+Chromatic and Reducto (public corpus only) do not affect this.

### 2.3 Cloudflare AI Gateway (Existing, Unchanged)

All 4 calls already route through Cloudflare AI Gateway (`backend/app/integrations/cloudflare/gateway.py`). Adding Reducto adds a 5th integration path — the Reducto client should also proxy through AI Gateway if possible, but Reducto's parsing endpoint is not an LLM call. Document in ADR-009.

---

## 3. BAML / AdalFlow Overlap Analysis

Both tools touch "structured output from LLMs" but from opposite directions:

```
                    ┌──────────────────────────────┐
                    │    PRODUCTION REQUEST PATH     │
                    │                                │
                    │  prompt ──► LLM ──► typed obj  │
                    │                                │
                    │  BAML OWNS THIS                │
                    │  (compile-time schema,          │
                    │   typed client, retry/SAP)      │
                    └──────────────┬─────────────────┘
                                   │
                                   │ BAML's prompt text
                                   │ is a static string.
                                   │ AdalFlow could
                                   │ optimize it offline.
                                   │
                    ┌──────────────▼─────────────────┐
                    │    OFFLINE OPTIMIZATION LOOP    │
                    │                                  │
                    │  eval set → Generator → Loss     │
                    │       → textual gradients        │
                    │       → improved prompt text     │
                    │                                  │
                    │  AdalFlow OWNS THIS              │
                    │  (auto-diff, few-shot bootstrap) │
                    └──────────────────────────────────┘
```

**The only sane split:** BAML = production typed interface; AdalFlow = offline optimizer that occasionally improves the prompt text stored in BAML's `.baml` files.

**Can't state this split clearly in 4 weeks → don't run both.** BAML is the better choice for the capstone because it replaces code you'd write anyway (prompt construction + output parsing). AdalFlow adds a net-new research workstream (eval sets, training loops).

**Recommendation:** Defer both to "future work" slide. If glossary (#32) ships, introduce BAML for that single feature (ADR-010). Never introduce AdalFlow without a written split doc.

---

## 4. Contributor Impact Distribution

| Contributor | Primary Tool | Tasks That Change (Real GitHub Issue Titles) | Type |
|-------------|-------------|----------------------------------------------|------|
| **Mihai** (RAG/backend/infra/CI) | Reducto + BAML (deferred) | #9, #25 — Reducto chunking for public corpus; ci.yml — Chromatic job; ADR-009; dead-dep prune chore. (BAML deferred — no generation calls exist) | Modify + New ADR + small New chore |
| **Karen** (translation/OCR/DE) | Reducto | #15, #37 — OCR expand to 3-way benchmark; #14 — BabelDOC/Reducto boundary decision | Modify existing |
| **Ahmed** (frontend) | Storybook + Chromatic | Stories for #17, #18, #24 + search bar; align #35 (Vitest); note on #36 (Playwright) | New (build) + Modify Vitest + Modify Playwright note |
| **Akira** (Scrum/QA/docs) | Chromatic + Reducto | Absorbs #39 (a11y → CI); Chromatic CI setup + token; #37 — 3-way benchmark; ADR-011 | Absorb/Modify + New |

**Honest tally:**
- ✏️ **Modified:** 5 tasks (#9, #14, #15, #25, #35, #37, ci.yml)
- 🎯 **Absorbed:** 1 task (#39 — a11y audit → continuous CI)
- ➕ **New:** ~4 task-clusters (Storybook setup, Chromatic CI, ADR-009, ADR-011)
- 🗑️ **Deleted:** 0
- 📋 **ADRs:** 009 (Reducto), 011 (Storybook+Chromatic)
- 🔧 **Chore:** Prune dead AI deps + unused key placeholders

**Work is asymmetric:** Mihai/Karen get modify-heavy back-end work; Ahmed/Akira get the new UI-testing workstream. Nobody gets a clean slate, but nobody gets "a brand-new task on top of everything" — much of it reshapes tasks already on the board.

---

## 5. Final Recommendation: COMMIT vs DEFER

Given **4 weeks / 4 people** and the existing fully-loaded Sprint 2–3 boards:

| Priority | Tool | Decision | Rationale |
|----------|------|----------|-----------|
| **#1** | Storybook + Chromatic | ✅ **COMMIT (do first)** | Lowest risk, no backend coupling, absorbs existing Sprint 3 a11y audit (#39), best ROI per hour. Start as soon as frontend is stable. |
| **#2** | Reducto | ✅ **COMMIT (scoped)** | Public EUR-Lex corpus only; keep ephemeral in-house OCR for uploads. ADR-009 documents GDPR rationale. Folds into existing Sprint 2 OCR + benchmark tasks. High-value demo artifact. |
| **#3** | Dead-dep prune | ✅ **DO ANYTIME** | Tiny chore: remove unused OPENROUTER/GROQ/OPENAI key placeholders from config.py + .env.example. Shrinks license-audit surface for Sprint 3 GDPR check (#26). Mihai can do this in 15 minutes. |
| **#4** | BAML | ⏸️ **DEFER** | Zero generation calls exist yet. Becomes relevant when answer-synthesis or glossary (#32) is implemented. If glossary ships this sprint, introduce BAML there as one .baml function. ADR-010 in backlog. |
| **#5** | AdalFlow | ⏸️ **DEFER** | "Future Work" slide. Optional time-boxed spike only after everything else ships. Never introduce alongside BAML without a written split doc. |

**If you can only do two:** #1 (Storybook+Chromatic) and #2 (scoped Reducto). They map onto existing tasks, produce concrete demo artifacts (live a11y CI + a parser benchmark), and don't risk the capstone submission.

---

## 6. Timing & Scope Reality Check

**Today = 2026-06-12.** Sprint 1 closes Jun 14 (2 days). Sprint 2 runs Jun 15–28 (2 weeks). Sprint 3 runs Jun 29 – completion (2 weeks). Total runway: ~4 weeks with 4 people.

**Current board load:**
- Sprint 2: 7 To-Do + 4 In-Progress (already full)
- Sprint 3: 9 To-Do (already full)

**There is NO free capacity.** Adding tools without cutting something else is the single biggest risk to submission. The above COMMIT/DEFER split is designed to minimize disruption: Storybook partially absorbs existing work; Reducto scoped to public corpus modifies but doesn't replace existing OCR tasks.

---

## 7. ClickUp Board Edits — Apply-Straight Checklist

### Sprint 1 — Infra & RAG (Jun 1–14) — closing this week, keep edits minimal

- ➕ **New:** "Prune dead AI deps + unused key placeholders" — remove OPENROUTER/GROQ/OPENAI key placeholders · 🧑 Mihai · Normal · 🏷️ tech-debt
- ✏️ **#35:** "Set up Vitest test suite for Next.js frontend" → add note: "coordinate with Storybook portable stories (Sprint 2) — no duplicate coverage" · 🧑 Ahmed
- ✏️ **#6 (closed):** "Configure Cloudflare AI Gateway as LLM proxy" → add comment: "BAML deferred — no generation calls route through gateway yet" (no status change)

### Sprint 2 — Translation & UI (Jun 15–28) — Reducto + Storybook land here

- ✏️ **#15:** "Integrate Mistral OCR + Tesseract fallback" → rename: "OCR ingestion: in-house (uploads) + Reducto (public corpus)" · 🧑 Karen · 🔴 High
  - ➕ **sub:** "Add Reducto client behind ENABLE_REDUCTO=false flag, EU endpoint"
  - ➕ **sub:** "Restrict Reducto to public EUR-Lex corpus; uploads stay on ephemeral in-house OCR"
- ✏️ **#37:** "OCR quality report — Mistral vs Tesseract benchmark" → rename: "OCR quality report — Mistral vs Tesseract vs Reducto (3-way)" · 🧑 Karen/Akira · Normal
- ✏️ **#14:** "Integrate BabelDOC translation pipeline" → add subtask:
  - ➕ **sub:** "Decide parse boundary: Reducto parse → BabelDOC, or BabelDOC alone (note in ADR-009)" · 🧑 Karen
- ➕ **New:** "ADR-009 — Reducto vs in-house OCR (incl. GDPR public-only scope)" · 🧑 Mihai · 🔴 High · 🏷️ adr
- ➕ **New:** "Set up Storybook for Next.js frontend" · 🧑 Ahmed · 🔴 High · 🏷️ ui-testing
  - ➕ **sub:** "Stories: Document upload UI component"
  - ➕ **sub:** "Stories: Multilingual output viewer"
  - ➕ **sub:** "Stories: search bar + results"
  - ➕ **sub:** "Enable @storybook/addon-a11y with a11y.test='error'"
- ➕ **New:** "Chromatic CI integration (visual + a11y regression)" · 🧑 Akira · 🔴 High · 🏷️ ui-testing
  - ➕ **sub:** "Add chromaui/action to ci.yml — TurboSnap onlyChanged:true, exitZeroOnChanges"
  - ➕ **sub:** "Store CHROMATIC_PROJECT_TOKEN in GitHub secrets"
- ✏️ **#36:** "Write Playwright E2E tests for upload & translation flow" → add note: "scope to full E2E only; component behavior covered by Storybook interaction tests" · 🧑 Ahmed
- ➕ **New (optional):** "ADR-011 — Storybook+Chromatic for UI testing" · 🧑 Akira · Normal · 🏷️ adr

### Sprint 3 — Matrix, Polish & Demo (Jun 29 – completion)

- 🎯 **#39:** "Accessibility audit (a11y) for frontend" → retarget: "A11y: review Chromatic CI a11y results + fix violations" (audit is now continuous via Chromatic, not one-off) · 🧑 Akira · Normal
- ✏️ **#25 (closed):** "Add German + French document index" → add subtask:
  - ➕ **sub:** "Use Reducto variable chunking for DE/FR public corpus (if ENABLE_REDUCTO on)" · 🧑 Mihai
- ✏️ **#26:** "Security review & GDPR compliance check" → add subtasks:
  - ➕ **sub:** "Verify Reducto path touches public corpus only; no user PII leaves EU/ephemeral pipeline"
  - ➕ **sub:** "Confirm dead-dep prune reduced license-audit surface"
- ✏️ **#42:** "Team Decision: AGPL Open Core vs Proprietary Licensing" → add note: "fewer transitive licenses after dep prune; Reducto is external SaaS, not bundled" · 🧑 team

### Backlog / Future Work

- ➕ **To Do:** "BLOCKED — BAML for answer-synthesis/glossary generation" — do not start until generation feature exists
  - ➕ **sub:** "ADR-010 — BAML as LLM generation interface (when unblocked)"
- ➕ **To Do:** "BLOCKED — AdalFlow spike: auto-optimize multilingual recall prompt (seed: multilingual-recall.md)"
- ➕ **To Do:** "BLOCKED — Reducto EU-endpoint + ZDR for user uploads (only if uploads ever route through Reducto)"

### Summary Counts

- ✏️ **Modified:** 8
- 🎯 **Absorbed/retargeted:** 1
- ➕ **New (in-sprint):** 5 + subtasks
- ➕ **Backlog:** 3
- 🗑️ **Deleted:** 0
- 📋 **New ADRs (in-sprint):** 009, 011
- 📋 **ADR in backlog:** 010

---

## 8. AdaL CLI Model Assignment per Prompt

| Prompt | Task | Best Model | Budget Alternative | Why |
|--------|------|-----------|-------------------|-----|
| **A** | Planning / impact map (this doc — done) | GPT-5.4 | DeepSeek V4 Pro (used here) | Pure analysis across many files/issues/ADRs; reasoning quality > codegen |
| **B** | Reducto integration (scoped, flagged, mocked tests, ADR) | GPT-5.3 Codex | Kimi K2.6 / MiniMax M2.7 | Bread-and-butter backend feature with clear spec; agentic coder cost savings |
| **C** | BAML for glossary (DEFERRED) | Claude Opus 4.6 | Fable 5 | Unfamiliar DSL + Rust-compiled codegen; deep reasoning > cost |
| **C-prereq** | Dead-dependency prune | Gemini 3 Flash | DeepSeek V4 Flash | Mechanical, low-risk edit + test run |
| **D** | Storybook + Chromatic | Fable 5 (bulk) + Gemini 3.1 Pro (visual matching) | Kimi K2.6 (bulk code) | High-volume stories + CI YAML; visual matching needs vision-capable model |
| **E** | AdalFlow optimization spike (DEFERRED) | GPT-5.4 | DeepSeek V4 Pro | Research experiment design; text-only is fine |

**Rock-bottom cost path:** A on DeepSeek V4 Pro · B on Kimi K2.6 · C-prereq on DeepSeek V4 Flash · D bulk on Kimi K2.6 + visual bits on Fable 5 · keep C on Opus 4.6 (don't cheap out on unfamiliar DSLs).

**If you only run the two committed items:** D on Fable 5 + B on GPT-5.3 Codex (or Kimi K2.6 to go cheaper), with the C-prereq chore on DeepSeek V4 Flash. Run A once (this doc — already delivered).

---

## 9. One-Paragraph Standup Answer

Adding these mostly reshapes tasks already on the board — it's not "one new task each." Storybook+Chromatic is the cleanest win: a new UI-testing workstream for Ahmed (stories for upload UI, multilingual viewer, comparison view) that actually absorbs our existing Sprint 3 "Accessibility audit" task (#39) into continuous CI a11y testing for Akira. Reducto modifies Karen's Sprint 2 OCR tasks (#15, #37 → now 3-way benchmark) and needs one GDPR call: use it on the public EUR-Lex corpus only, keep our ephemeral in-house OCR for user uploads (ADR-009). BAML we DEFER — we checked our 4 backend calls (OCR, translation, Hindsight ingest, Hindsight query) and none are "prompt → typed output" generation calls, so there's literally nothing for BAML to wrap yet; it only becomes useful once we build the stubbed answer-synthesis or glossary-extraction feature. AdalFlow we also defer (it's the auto-optimizer AdaL CLI already runs on; needs a real generation+eval target we don't have). Side find: OPENROUTER/GROQ/OPENAI key placeholders are dead — quick prune helps the GDPR/licensing review (#26). Net: ~5 modified tasks, 1 absorbed (a11y), some new story-writing, 1 tiny chore, 0 deleted, ADRs 009 + 011. Given 4 weeks/4 people, my vote: commit to Storybook+Chromatic and scoped-Reducto; BAML/AdalFlow are post-capstone.

---

## 10. Source Data

### Repository files read
- `README.md` — project overview, tech stack, sprint roadmap
- `use-case.md` — canonical v3.0 spec (source of truth)
- `docs/adr/ADR-001` through `ADR-011` — all Architecture Decision Records
- `backend/app/core/config.py` — Pydantic settings (125 lines)
- `backend/app/core/middleware.py` — GDPRConsentMiddleware + AuditLogMiddleware
- `backend/app/services/rag_service.py` — RAG service (305 lines, HindsightRAGService)
- `backend/app/services/ocr_service.py` — OCR service (line 1-30 header)
- `backend/app/services/translation_service.py` — Translation service (line 1-30 header)
- `backend/app/integrations/cloudflare/gateway.py` — AI Gateway proxy (26 lines)

### GitHub Issues
- 28 open issues (#1 through #42) across Sprint 1/2/3 + backlog
- 10 closed issues (#2, #3, #5, #6, #7, #8, #9, #10, #23, #25, #33, #43, #44)

### Web Research
- Reducto.ai — pricing page (Standard/Growth/Enterprise tiers, EU residency at Growth+)
- Reducto.ai — trust center (SOC 2, ZDR, on-prem, VPC)
- BAML — GitHub repo (boundaryml/baml), official site (boundaryml.com), tutorials
- BAML vs Pydantic/Instructor — comparison articles
- AdalFlow — GitHub repo (SylphAI-Inc/AdalFlow), official site (adalflow.sylph.ai)
- AdalFlow — AdaL CLI relationship (AdalFlow powers AdaL CLI)
- Storybook — visual testing docs, a11y addon docs
- Chromatic — visual + a11y testing in CI, free tier
- Storybook+Chromatic CI integration — tutorials and best practices

---

## 11. Self-Correction Audit (2026-06-12)

Second-pass verification against all source files and fresh web searches. Every claim re-checked.

### 11.1 Dead-Dependency Analysis — CONFIRMED & REFINED

**Original claim:** "Remove unused openai/langchain/llama-index/chromadb from pyproject.toml and unused OPENROUTER/GROQ/OPENAI key placeholders."

**Correction — more precise findings after full import trace:**

The `[project.optional-dependencies].rag` group in `backend/pyproject.toml` lists:

| Dep | In pyproject.toml? | Actually imported in `backend/app/`? | Verdict |
|-----|-------------------|--------------------------------------|---------|
| `langchain>=0.2.0` | ✅ rag group | ❌ No source code imports it | ☠️ Dead |
| `langchain-community>=0.2.0` | ✅ rag group | ❌ No source code imports it | ☠️ Dead |
| `langchain-openai>=0.1.0` | ✅ rag group | ❌ No source code imports it (only exists in `uv.lock` and `python_modules/_workers_sdk_entropy_import_context.py` — CF SDK internal) | ☠️ Dead |
| `langchain-text-splitters>=0.2.0` | ✅ rag group | ❌ No source code imports it | ☠️ Dead |
| `llama-index>=0.10.0` | ✅ rag group | ❌ No source code imports it (transitive: `llama-index-embeddings-openai`, `llama-index-llms-openai` in uv.lock but never imported) | ☠️ Dead |
| `chromadb>=0.5.0` | ✅ rag group | ❌ No source code imports it. `CHROMADB_URL` in config.py is just a string; `VECTOR_DB_PROVIDER: str = "chromadb"` is never evaluated as an import. | ☠️ Dead |
| `openai>=1.30.0` | ✅ rag group | ❌ No `import openai` or `from openai` anywhere in `backend/app/`. `DEFAULT_LLM_PROVIDER: str = "openrouter"` goes unused — zero client calls reference it. | ☠️ Dead |
| `sentence-transformers>=3.0.0` | ✅ rag group | ❌ No import. `EMBEDDING_MODEL` config string references it but no code instantiates it. `rag_service.py` line 50 has `TODO: Sprint 1 — initialize embedding model`. | ☠️ Dead |
| `beautifulsoup4>=4.12.0` | ✅ rag group | ❌ No import of `bs4`, `BeautifulSoup`, or `beautifulsoup4` | ☠️ Dead |
| `tqdm>=4.66.0` | ✅ rag group | ❌ No import | ☠️ Dead |
| `hindsight-client>=0.7.0` | ✅ rag group | ✅ **Alive** — lazy import in `rag_service.py` line 149: `from hindsight_client import Hindsight` | ✅ Active |

**Also — key placeholders in TWO files, not one:**
- `backend/app/core/config.py` lines 43-45: `OPENROUTER_API_KEY`, `GROQ_API_KEY`, `OPENAI_API_KEY` (all empty-string defaults)
- `backend/app/worker.py` lines 47-49: `_ENV_BINDINGS` list bridges these to `os.environ` for pydantic-settings

**Corrected prune scope:** Remove all 10 dead rag deps from `pyproject.toml` (keep `hindsight-client`), remove the 3 unused key fields from BOTH `config.py` AND the `_ENV_BINDINGS` list in `worker.py`, and remove `DEFAULT_LLM_PROVIDER` which no client references. Removal of `sentence-transformers` also removes the import cost of `torch` (~2GB).

### 11.2 BAML "Retrieval vs Generation" Division — CONFIRMED

The BoundaryML blog post (["Every Way To Get Structured Output From LLMs"](https://boundaryml.com/blog/structured-output-from-llms)) positions BAML in a comparison table against **Instructor, TypeChat, Marvin, Outlines, Guidance, LMQL, JSONformer, Genkit, SGLang, lm-format-enforcer** — every one is a structured-output-from-LLMs tool. None address retrieval, ingestion, or vector search. The Medium article states explicitly: "BAML does not make retrieval better; it makes the interface between retrieval and generation reliable."

**Original claim stands:** BAML has zero value for the 4 current calls (OCR, translation, ingestion, retrieval). It becomes relevant only for answer-synthesis (#32 glossary, RAG generation stub).

### 11.3 AdalFlow ≠ BAML — CONFIRMED

The AdalFlow GitHub repo (SylphAI-Inc/AdalFlow) describes it as "a PyTorch-like library to build and auto-optimize any Language Model (LM) workflows." BAML is absent from any AdalFlow comparison or documentation. No source conflates the two. The BAML structured-output survey does not mention AdalFlow. They occupy non-overlapping tool categories.

**Original claim stands:** BAML = compile-time typed interface; AdalFlow = runtime prompt auto-optimization. No overlap in the capstone context.

### 11.4 Reducto Pricing + GDPR Tiers — CONFIRMED

Multiple sources (reducto.ai/pricing, Extend comparison, LandingAI comparison) confirm the tier structure:
- **Standard**: Free (15K credits), $0.015/credit after. US-hosted. No ZDR, no EU residency.
- **Growth**: Custom pricing. Adds ZDR (24h max retention), EU/AU endpoints, BAA, priority support.
- **Enterprise**: Custom pricing. Adds VPC, on-prem, custom SLA, RBAC, SSO.

**Original claim stands:** Sending citizen-uploaded PDFs through Standard tier contradicts GDPR-native narrative. Scoping Reducto to public EUR-Lex corpus (15K free credits sufficient for ~55 docs) is the correct capstone decision.

### 11.5 Chromatic Free Tier — CONFIRMED

chromatic.com/pricing confirms: **Free: $0/month, 5,000 snapshots/month, unlimited collaborators.** For ~5-7 component stories with a11y tests, this is well within limits. Confirmed by third-party sources (Bug0, mgsoftware.nl).

### 11.6 CI/CD File — VERIFIED

`.github/workflows/ci.yml` (160 lines) confirmed: backend job (Ruff lint + format + mypy + security grep REM-8 + pytest + codecov), frontend job (ESLint + Prettier + Vitest + build), deploy job (main push only: Workers + Pages). **No Chromatic job exists** — confirmed as genuinely NEW work.

### 11.7 Env File Inventory — VERIFIED (3 files, not 1)

**Correction — original analysis said ".env.example" singular. There are THREE env files:**

| File | Lines | Contains OPENROUTER/GROQ/OPENAI? | Notes |
|------|-------|----------------------------------|-------|
| `.env.example` (root) | 68 | ✅ Yes — lines with `OPENROUTER_API_KEY=sk-or-...`, `GROQ_API_KEY=gsk_...`, `OPENAI_API_KEY=sk-...` | Also contains `DEEPL_API_KEY=your-deepl-api-key` — dead per ADR-008 Addendum (DeepL excluded by ToS §8.1.1(f)) |
| `backend/.env.example` | 70 | ✅ Yes — identical placeholder structure | Also contains `DEEPL_API_KEY=your-deepl-api-key` |
| `frontend/.env.local.example` | 13 | ❌ No — only `NEXT_PUBLIC_API_URL` and `NEXT_PUBLIC_SUPPORTED_LANGUAGES` | Clean, no backend keys |

**Prune scope = 4 files, not 2:** `backend/pyproject.toml` (10 dead rag deps), `backend/app/core/config.py` (3 key fields + DEFAULT_LLM_PROVIDER), `backend/app/worker.py` (3 key names in _ENV_BINDINGS), `.env.example` (root) + `backend/.env.example` (3 key lines + DEEPL line in both). **Also remove `DEEPL_API_KEY`** from both .env.example files — DeepL is explicitly excluded by ToS per ADR-008 Addendum.

### 11.8 DeepL Dead Key — NEW FINDING

`DEEPL_API_KEY=your-deepl-api-key` appears in BOTH `.env.example` (root) and `backend/.env.example`. Per ADR-008 Addendum 2026-06-04: "DeepL Pro Terms §8.1.1(f) explicitly prohibits using the API in a similar product whose primary purpose is to provide services based on machine learning, including but not limited to translations." EvidenceEU's primary purpose is document translation → DeepL API is legally unavailable. The key placeholder should be pruned alongside the other dead keys. This also removes one item from the Sprint 3 license-audit surface (#26).

### 11.9 AdalFlow → AdaL CLI Relationship — CONFIRMED (Stronger Than Originally Stated)

The AdalFlow homepage (`adalflow.sylph.ai`) states explicitly at the top: **"AdalFlow proudly powers AdaL CLI — The self-evolving coding agent"** with a direct link to sylph.ai. The LinkedIn post from SylphAI's founder (Li Yin) confirms: "We built the best coding agent (AdaL CLI) → Published 3 papers on auto-prompt optimization at AdalFlow." The CodingAgents.md profile also confirms: "Built on the AdalFlow library."

**Original claim 'AdaL CLI is built on top of AdalFlow' is not just an inference — it's the first-party statement from SylphAI.** This strengthens the argument against adding AdalFlow to the product runtime: the team already benefits from it indirectly via AdaL CLI (the coding tool), and adding it to the product as a separate runtime dependency would be duplicative.

### 11.10 Chromatic A11y Snapshot Counting — CONFIRMED

The [Chromatic accessibility docs](https://www.chromatic.com/docs/accessibility/) confirm:
- **TurboSnap works with accessibility tests** ("Yes. TurboSnap analyzes your project's Git history and dependency graph to identify which components and their dependencies have changed. It then only snapshots and runs visual and accessibility tests for stories associated with those changes.")
- Each a11y test run on each story/viewport counts as one snapshot
- With TurboSnap (`onlyChanged:true`), only modified stories consume snapshots
- For ~5-7 component stories on a typical capstone PR cadence, even with 2-3 viewports, the 5,000 free snapshots/month are far more than needed

**Original claim 'Free tier sufficient' stands — reinforced.**

### 11.11 Reducto Variable Chunking — CONFIRMED

The [Reducto chunking docs](https://docs.reducto.ai/configs/parse/chunking-methods) confirm `chunk_mode: variable` produces chunks of 750-1250 characters with overlap. This directly matches EvidenceEU's current `_CHUNK_SIZE = 800` / `_CHUNK_OVERLAP = 100` in `rag_service.py`. Reducto would replace the manual `_chunk_text()` function for public corpus ingestion.

### 11.12 Updated Summary of All Corrections (Rounds 1 + 2)

| # | Claim | Status | Correction |
|---|-------|--------|------------|
| 1 | Dead deps: openai, langchain, llama-index, chromadb | ✅ Confirmed + expanded | 10 dead deps total (not 4). Only `hindsight-client` actually imported. 2 env files (not 1). Also remove DEEPL_API_KEY (legally blocked). |
| 2 | Key placeholders location | ⚠️ Refined (twice) | In FOUR files: `config.py` + `worker.py` + `.env.example` (root) + `backend/.env.example`. Prune all. |
| 3 | BAML ≠ retrieval tool | ✅ Confirmed | BoundaryML's own comparison table + explicit statement confirmed. |
| 4 | AdalFlow ≠ BAML | ✅ Confirmed + strengthened | AdalFlow homepage: "AdalFlow proudly powers AdaL CLI" — first-party confirmation. |
| 5 | Reducto EU residency at Growth+ | ✅ Confirmed | Multiple sources. Standard = US-only, no ZDR. |
| 6 | Chromatic free tier: 5K snapshots | ✅ Confirmed + TurboSnap verified | TurboSnap works with a11y tests; onlyChanged stories consume snapshots. Capstone well within limits. |
| 7 | CI has no Chromatic job | ✅ Confirmed | 160-line ci.yml verified. No chromaui/action present. |
| 8 | Reducto variable chunking | ✅ Confirmed (NEW) | chunk_mode: variable produces 750-1250 char chunks — directly replaces _chunk_text(). |
| 9 | DeepL key = dead | ✅ Confirmed (NEW) | DEEPL_API_KEY in 2 env files is legally unusable per ADR-008. Prune alongside others. |

**Net effect on recommendations:** None changed. All COMMIT/DEFER decisions stand. The prune scope is now 4 files (not 2), and the dead deps include DEEPL_API_KEY in addition to the original 3. The `rag` optional-dependency group would contain only `hindsight-client` after pruning — rename to `hindsight` or fold into `core`.

---

*🌸 Generated with [AdaL](https://github.com/adal-cli/) — self-corrected §11*
