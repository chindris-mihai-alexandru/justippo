# Task Impact Classification — New Stack vs Open Issues

**Date:** 2026-06-14  
**Context:** Sprint 2 midpoint — Reducto (ADR-009), BAML (ADR-010), Storybook+Chromatic (ADR-011), AdalFlow experiment, and pruned dead AI deps are now shipped. This document classifies the impact of these additions on every remaining open GitHub issue (= ClickUp task).

**New stack components:**
- **Reducto** — agentic OCR for public EUR-Lex corpus, `scripts/seed_documents.py`, `ENABLE_REDUCTO` flag, 18 unit tests (ADR-009)
- **BAML** — type-safe LLM generation for domain glossary extraction, `backend/baml_src/`, `glossary_service.py`, 14-file generated client (ADR-010)
- **Storybook 8.6 + Chromatic** — 8 components with stories, a11y CI gate (axe-core WCAG 2.1 AA), TurboSnap visual regression (ADR-011)
- **AdalFlow** — offline Text-Grad prompt optimization in `experiments/adalflow/` (791 lines, isolated deps)
- **Pruned dead AI deps** — LangChain, unused LLM SDKs removed from `pyproject.toml`

**Impact legend:**
| UNCHANGED | No effect from new stack |
| SLIGHT | Minor scope change, partial completion, or updated context |
| MID | Significant scope shift — work partially done, remaining work restructured |
| COMPLETE | Task is fully done but issue is still open |
| ABSORBED | Task superseded by a continuous CI gate or architectural decision |
| DONE-ALREADY | Code shipped, tested, deployed — issue can be closed |
| NEW | Task not previously tracked; should be created |

---

## Classification Table

| # | Sprint | Task Title | Owner | Impact | Reason | Concrete Edit |
|---|--------|-----------|-------|--------|--------|---------------|
| 15 | Sprint 2 | 🔍 Integrate Mistral OCR + Tesseract fallback | Mihai, Akira | **DONE-ALREADY** | `ocr_service.py` is live — Mistral OCR (primary) + Tesseract fallback both wired, routed through CF AI Gateway, deployed to Cloudflare Workers. ADR-009 documents the boundary: user uploads = in-house OCR (Mistral+Tesseract), public corpus = Reducto (optional). Reducto does NOT replace this task — it extends the seeding pipeline. | Close issue. Code shipped in Sprint 1 and is deployed at `evidence-eu-api.mc146.workers.dev`. |
| 37 | Sprint 2 | 📊 OCR quality report — Mistral vs Tesseract benchmark | Akira | **SLIGHT** | Reducto (ADR-009) adds a third path. `docs/testing/ocr-benchmark.md` already has the 3-way table (Mistral / Tesseract / Reducto). Task expands from 2-way to 3-way benchmark. Benchmark results are still pending Karen + Akira (validation pass not yet run). | Rename to "3-way OCR benchmark: Mistral vs Tesseract vs Reducto". Update description to reference ADR-009 and `docs/testing/ocr-benchmark.md`. |
| 32 | Sprint 2 | 📚 Domain glossary management — legal term consistency EN/DE/FR | Karen | **MID** | **Extraction layer is DONE** — BAML (`glossary_service.py`, `backend/baml_src/glossary.baml`) extracts `GlossaryTerm[]` from document chunks via `b.ExtractGlossaryTerms()`. Code shipped (ADR-010). **Remaining:** (1) `GlossaryService.insert_terms()` → D1 `glossaries` table per ADR-005 schema, (2) inject glossary into translation API at translate time, (3) seed ~50 initial terms. | Update description: mark extraction as done via BAML/ADR-010. Scope remaining work to D1 storage + translation injection. |
| 17 | Sprint 2 | 📤 Document upload UI component (Next.js) | Ahmed | **DONE-ALREADY** | `DocumentUploader` component has 6 stories (`Idle`, `DragOver`, `FileSelected`, `ErrorFileTooLarge`, `ErrorWrongType`, `DismissError`) in `frontend/src/components/document/DocumentUploader.stories.tsx`. Component is rendered in Storybook, interaction tests via `play()` functions cover drag-over, file selection, and error states. Two edge-case stories are placeholders (Sprint 3). | Close issue. Component shipped. Placeholder stories tracked in ADR-011 Gap Assessment. |
| 39 | Sprint 3 | ♿ Accessibility audit (a11y) for frontend | Akira | **ABSORBED** | ADR-011's CI gate replaces the one-time audit. `@storybook/addon-a11y` runs axe-core (WCAG 2.1 AA) on every PR via `test-storybook`. Global default is `test: "error"`. **Remaining:** 6 of 8 components have `a11y: { test: "off" }` due to pre-existing contrast issues — these are Sprint 3 TODOs with explicit markers in each story file. | Update description: absorbed by ADR-011. Remaining work = fix contrast/color in 6 module CSS files, flip to `test: "error"`, verify all 8 pass in CI. No longer a separate audit task. |
| 36 | Sprint 2 | 🎭 Write Playwright E2E tests for upload & translation flow | Akira | **SLIGHT** | ADR-011 defines Playwright as for full page journeys only — not component testing (Storybook owns that). No `playwright.config.ts` exists yet. `@playwright/test ^1.44.0` is installed but not configured. Task moves to Sprint 3 per ADR-011 testing boundary. | Move to Sprint 3. Update description: E2E scope = full page journeys (search→results→viewer, upload→translate→compare). Component testing is handled by Storybook (don't duplicate). |
| 35 | Sprint 1 | 🧪 Set up Vitest test suite for Next.js frontend | Akira | **SLIGHT** | Vitest 1.6 is configured (`vitest.config.ts`) with jsdom, `--passWithNoTests` flag. Zero test files exist. ADR-011 narrows Vitest scope to utilities/hooks only — component testing is Storybook's responsibility. Stories are NOT run through Vitest (version conflict: Vitest 1.6 vs Storybook Vitest addon requires 2.x). | Update description: Vitest scope = utilities/hooks/API client logic only (`*.test.ts`). Stories cover component testing. Task = write tests for any utility functions created in Sprint 3. |
| 18 | Sprint 2 | 📖 Multilingual output viewer (Next.js) | Ahmed | **MID** | Components exist with stories — `SearchResults` (3 stories), `DocumentViewer` (5 stories), `DocumentComparison` (5 stories, full a11y). Components are tested in isolation with mocked data. The viewer **page** that assembles them and wires real API data may still be pending. | Update description: component layer done (Storybook). Remaining = page assembly, real API wiring, and the viewer page route. |
| 19 | Sprint 2 | 🔗 Connect frontend to backend API (end-to-end) | Mihai, Ahmed | **UNCHANGED** | New stack doesn't directly affect API wiring. Storybook tests use mocked props — they don't call real APIs. The `NEXT_PUBLIC_API_URL` is configured but frontend→backend integration through the proxy Worker is still a Sprint 2 deliverable. | No edit needed. Task remains as-is. |
| 14 | Sprint 2 | 🌍 Integrate BabelDOC translation pipeline | Karen | **SLIGHT** | ADR-008 addendum (2026-06-04) already scoped this: BabelDOC cannot run in Pyodide (needs PyTorch, ONNX, disk I/O). Sprint 2 capstone demo uses CF Workers AI `m2m100-1.2b` (`translation_service.py`, shipped). BabelDOC is post-graduation Docker sidecar for community edition. | Update description: note capstone uses m2m100 (shipped). BabelDOC is community-edition post-graduation Docker sidecar (ADR-008). No BabelDOC wiring needed for capstone. |
| 21 | Sprint 2 | 🚀 End-to-end demo: EN→DE document pipeline | Mihai, Ahmed, Karen | **SLIGHT** | Demo now has more to show: Reducto's agentic OCR on EUR-Lex PDFs, BAML glossary extraction, Storybook component catalog with a11y scores, Chromatic visual regression dashboard. Demo script should include these. | Update demo script to showcase new stack additions. Add 30s for Reducto chunking demo + 30s for BAML glossary extraction + 30s for Storybook a11y report. |
| 20 | Sprint 2 | 🧪 QA: Translation accuracy test cases | Akira, Karen | **UNCHANGED** | Translation uses m2m100-1.2b (unchanged by new stack). Test cases are for translation quality assessment — not affected by Reducto, BAML, or Storybook. | No edit needed. |
| 22 | Sprint 2 | 🎬 Sprint 2 Review recording | Mihai, Ahmed, Karen | **UNCHANGED** | Process task — recording logistics unaffected. | No edit needed. |
| 24 | Sprint 3 | 🗺️ Cross-border document comparison view | Ahmed | **MID** | `DocumentComparison` component exists with 5 stories (`SideBySide`, `InlineMode`, `SourceOnly`, `TabSwitching`, `ExpandModifiedBlock`) — full a11y (`test: "error"`). Component is tested in isolation. The full-page comparison view (routing, real data from API) remains Sprint 3 work. | Update description: DocumentComparison component + stories shipped (ADR-011). Remaining = page route, real API data binding, Matrix exchange integration. |
| 26 | Sprint 3 | 🔒 Security review & GDPR compliance check | Mihai, Karen | **SLIGHT** | Scope slightly reduced: (1) Reducto GDPR boundary is already documented (ADR-009 — public corpus only, never touches user data), (2) dead AI deps pruned from `pyproject.toml` reduce dependency attack surface, (3) REM-8 CI grep check enforces no direct LLM provider URLs. | Update description: note Reducto public-corpus-only boundary documented (ADR-009), dead deps pruned, REM-8 enforced in CI. Review scope = remaining services + Matrix + D1. |
| 34 | Sprint 1 | 🧪 Set up pytest test suite for FastAPI backend | Akira | **UNCHANGED** | Backend test infrastructure not directly affected. Reducto tests exist (`backend/tests/unit/test_reducto_ingest.py`, 18 tests). General pytest setup (fixtures, CI integration) is still pending. | No edit needed. |
| 38 | Sprint 3 | ⚡ Performance test: /query endpoint under load | Akira | **UNCHANGED** | Not affected by new stack. | No edit needed. |
| 27 | Sprint 3 | 📝 Final Design & Testing document | Akira, Karen | **UNCHANGED** | Document deliverable — scope unchanged but now has more content to include (3 new ADRs, testing boundary, benchmark docs). | No edit needed (just more to write). |
| 28 | Sprint 3 | 🚀 Production deploy to Cloudflare (final) | Mihai, Ahmed | **UNCHANGED** | Deploy process unchanged. New stack is already in CI. | No edit needed. |
| 29 | Sprint 3 | 🎥 Record 15–20 min final capstone demo | Mihai, Ahmed, Karen | **UNCHANGED** | Process task. Will naturally showcase new stack. | No edit needed. |
| 30 | Sprint 3 | 📦 Final code freeze & capstone submission | Mihai | **UNCHANGED** | Process task. | No edit needed. |
| 31 | Sprint 3 | 🎬 Sprint 3 Review recording | Ahmed, Akira, Karen | **UNCHANGED** | Process task. | No edit needed. |
| 13 | Sprint 1 | 🎬 Sprint 1 Review recording | All 4 | **UNCHANGED** | Sprint 1 is over — this may be stale. | Consider closing if recording was completed. |
| 12 | Sprint 1 | 📋 Sprint 1 Design & Testing doc section | Akira, Karen | **UNCHANGED** | Sprint 1 is over. D&T doc was started but this specific Sprint 1 section may be stale. | Consider closing or folding into #27 (final D&T doc). |
| 11 | Sprint 1 | 🎨 UI wireframes – document upload & results flow | Ahmed, Akira, Karen | **UNCHANGED** | Sprint 1 is over. Wireframes were likely done (components exist in Storybook). | Consider closing if wireframes were completed. |
| 40 | Sprint 1 | 📋 Review & finalize docs/requirements.md (SRS) | All 4 | **UNCHANGED** | Documentation task — SRS review is a capstone rubric requirement. | No edit needed. |
| 42 | (team) | 🏛️ AGPL Open Core vs Proprietary Licensing Strategy (ADR-008) | All 4 | **UNCHANGED** | Licensing decision is a team discussion (Sprint 3 per ADR-008 timeline). Not affected by new stack — Reducto/BAML/Storybook are all permissively licensed or SaaS. | No edit needed. |
| 4 | Backlog | 📅 Schedule faculty check-in: Dr. Robert Steele | Mihai | **UNCHANGED** | Administrative. | No edit needed. |
| 1 | Backlog | 🌐 Decide on domain name | Mihai | **UNCHANGED** | Administrative. | No edit needed. |

---

## Summary Statistics

| Impact | Count | Issues |
|--------|-------|--------|
| **DONE-ALREADY** | 2 | #15 (Mistral+Tesseract), #17 (DocumentUploader) |
| **ABSORBED** | 1 | #39 (a11y audit → ADR-011 CI gate) |
| **MID** | 4 | #32 (glossary — extraction done, storage+injection remain), #18 (viewer — components done, page assembly pending), #24 (doc comparison — component done, full page pending) |
| **SLIGHT** | 7 | #37 (OCR benchmark → 3-way), #36 (Playwright → Sprint 3), #35 (Vitest scope narrowed), #14 (BabelDOC → m2m100 for capstone), #21 (demo script expanded), #26 (security scope reduced), #19 (unchanged but adjacent) |
| **UNCHANGED** | 15 | #20, #22, #34, #38, #27, #28, #29, #30, #31, #13, #12, #11, #40, #42, #4, #1 |

**Total open issues:** 29  
**Issues directly affected by new stack:** 14 (DONE-ALREADY + ABSORBED + MID + SLIGHT)  
**Issues unchanged:** 15 (process, docs, backlog, unrelated)

---

## Flagged Tasks — Detailed Reasoning

### 🔴 DONE-ALREADY (close immediately)

**#15 — Integrate Mistral OCR + Tesseract fallback**
- `backend/app/services/ocr_service.py` (641 lines): `OCRService.process()` → `_process_mistral()` (primary) → `_process_tesseract()` (fallback)
- Mistral routes through CF AI Gateway via `get_gateway_url("mistral", "v1/ocr")`
- Tesseract uses `pytesseract` via thread pool executor (non-blocking async)
- All file bytes processed in-memory (ephemeral, GDPR-safe)
- Deployed to `evidence-eu-api.mc146.workers.dev`
- ADR-009 documents the boundary: this is the user-upload path; Reducto handles public corpus seeding only
- **Action:** Close the issue

**#17 — Document upload UI component (Next.js)**
- `frontend/src/components/document/DocumentUploader.tsx` exists
- 6 stories: `Idle`, `DragOver`, `FileSelected`, `ErrorFileTooLarge`, `ErrorWrongType`, `DismissError`
- Interaction tests via `play()`: `userEvent.upload()`, `userEvent.hover()`, `expect().toHaveTextContent()`, `expect().toBeEnabled()`
- Two edge-case stories are placeholders (flaky in headless) — tracked in ADR-011 Gap Assessment
- **Action:** Close the issue

### 🟡 ABSORBED (task superseded)

**#39 — Accessibility audit (a11y) for frontend**
- ADR-011 CI gate: `@storybook/addon-a11y` → axe-core WCAG 2.1 AA on every PR
- Global default: `a11y: { test: "error" }` in `.storybook/preview.ts`
- CI step: `npx test-storybook --url http://localhost:6006` enforces this
- 2 components pass today: `SearchBar`, `DocumentComparison` (both `test: "error"`)
- 6 components opted out with `test: "off"` + `TODO: Sprint 3` markers (pre-existing contrast issues)
- Sprint 3 work reduced to: fix 6 CSS files → flip to `test: "error"` → verify CI
- **Action:** Update issue — absorbed by ADR-011. Remaining = fix 6 module CSS files.

### 🟠 MID (significant scope shift)

**#32 — Domain glossary management**
- Extraction layer shipped: BAML `glossary_service.py` (89 lines) → `b.ExtractGlossaryTerms()` → `List[GlossaryTerm]`
- `GlossaryTerm` fields map 1:1 to ADR-005 D1 schema (`term_en`, `term_de`, `term_fr`, `definition`)
- Remaining work:
  1. `GlossaryService.insert_terms()` → D1 `glossaries` table
  2. Inject glossary into BabelDOC/m2m100 translation API at translate time
  3. Seed ~50 initial legal/administrative terms (EUR-Lex multilingual glossary)
- **Action:** Update issue — mark extraction done via BAML (ADR-010). Scope remaining to storage + injection.

**#18 — Multilingual output viewer**
- 3 components with stories shipped: `SearchResults` (3 stories), `DocumentViewer` (5 stories), `DocumentComparison` (5 stories, full a11y)
- All tested in isolation with mocked data
- Viewer **page** that assembles these and wires real API data may still be pending
- `DocumentComparison` story already covers tab switching (`aria-selected`) and expand/collapse (`aria-expanded`)
- **Action:** Update description — note component layer done, remaining = page assembly + API wiring.

**#24 — Cross-border document comparison view**
- `DocumentComparison` component shipped with 5 stories, full a11y (`test: "error"`), tabs + ARIA attributes verified
- MOCK_BLOCKS fixture covers 4 block types: `unchanged`, `modified`, `added`, `removed`
- Full-page comparison view (routing, real API data, Matrix exchange integration) remains Sprint 3
- **Action:** Update description — component shipped, remaining = page route + real data + Matrix.

### 🔵 SLIGHT (minor scope change)

**#37 — OCR benchmark** → Now 3-way (Mistral vs Tesseract vs Reducto). Table exists in `docs/testing/ocr-benchmark.md`. Pending validation run.

**#36 — Playwright E2E** → Deferred to Sprint 3 per ADR-011 boundary. Component testing is Storybook's job.

**#35 — Vitest** → Scope narrowed to utilities/hooks only. Stories handle component testing. Zero test files today (expected).

**#14 — BabelDOC** → Capstone uses m2m100-1.2b (shipped in `translation_service.py`). BabelDOC is post-graduation Docker sidecar.

**#21 — E2E demo** → Demo script now includes Reducto chunking + BAML glossary + Storybook a11y. More to showcase.

**#26 — Security review** → Scope slightly reduced. Reducto GDPR boundary documented (ADR-009), dead deps pruned, REM-8 enforced in CI.

---

## Deferred / Stale Sprint 1 Tasks

Three Sprint 1 issues (#11, #12, #13) remain open. These are outside the new-stack analysis but should be triaged:

| # | Task | Recommendation |
|---|------|----------------|
| 13 | Sprint 1 Review recording | Close if recording was completed and uploaded |
| 12 | Sprint 1 D&T doc section | Fold into #27 (final D&T doc) or close if section was written |
| 11 | UI wireframes | Close if wireframes were completed (components exist in Storybook with stories) |

---

*Generated by AdaL — 2026-06-14. Covers all 29 open GitHub issues as of `gh issue list --state open`.*
