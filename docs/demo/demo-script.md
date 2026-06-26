# EvidenceEU — Demo Script: EN→DE Document Pipeline

**Issue:** #21
**Duration:** 15-20 minutes
**Presenter:** Mihai Chindriș
**Fallback:** If live API fails, use `frontend/public/demo-fallback.json` (static render)

---

## Opening — Problem Framing (1 min)

> "Over 40 million cross-border migrants live in the EU. When they receive a residence permit, tax form, or legal document in a language they don't speak, existing tools either break the layout (Google Translate) or cost €50+ per page (certified translators). EvidenceEU is a multilingual document intelligence platform that preserves layout, enforces legal terminology consistency, and enables cross-border document exchange — all at the edge, with zero server-side data retention."

---

## Architecture Overview (30 sec)

Three pillars:

1. **Edge-native pipeline** — Cloudflare Workers (Python/Pyodide) + Pages (Next.js). No origin server, no disk writes, GDPR Art. 25 by design.
2. **Layout-preserving translation** — BabelDOC sidecar (AGPL-isolated via HTTP boundary, ADR-012) for PDF layout; m2m100 for text-block translation via Cloudflare Workers AI.
3. **RAG-powered search** — Hindsight 4-way hybrid retrieval (dense + BM25 + rerank + graph) over EU public document corpus, with prompt injection defense (3-layer).

---

## Live Demo Flow (10 min)

### Step 1: Health Check

**Action:** `GET /api/v1/health/pipeline`
**Expected:** All components report "healthy" (OCR, translation, RAG, D1, Vectorize)
**Fallback:** Show `docs/demo/api-contracts.md` §health response shape

### Step 2: Upload Sample EN PDF

**Action:** `POST /api/v1/documents/` with `residence-permit-sample.pdf`
**Header:** `X-GDPR-Consent: demo`
**Expected:** `200 OK` — `doc_id`, `page_count`, OCR text with confidence scores
**Fallback:** Load `demo-fallback.json` → `upload` section

### Step 3: Show OCR Result

**Action:** Display extracted text in the upload response
**Expected:** Clean text extraction with >0.9 confidence; document classified as "form" with `language_code: "en"`
**Narrative:** "Mistral OCR extracts text at ~250ms per page. Tesseract is the fallback for low-confidence pages. Reducto handles the public EUR-Lex corpus separately (ADR-009)."

### Step 4: Translate EN→DE

**Action:** `POST /api/v1/translate/` with `document_id` + `target_language: "de"`
**Expected:** `200 OK` — `job_id`, `status: "done"`, `translated_pages` with German text
**Narrative:** "Cloudflare Workers AI m2m100-1.2b translates each text block. The glossary enforcement layer (ADR-005) injects legal terminology hints before translation and applies post-editing regex replacements after."

### Step 5: Open /viewer — Side-by-Side

**Action:** Navigate to `/viewer` (sessionStorage carries document data)
**Expected:** Left panel shows EN original with `lang="en"`; right panel shows DE translation with `lang="de"`
**Narrative:** "DocumentPanel components use ARIA `role='document'` and correct `lang` attributes for screen readers — WCAG 2.1 AA compliant."

### Step 6: Glossary Terms Applied

**Action:** Point out the glossary override notice in the viewer
**Expected:** "1 term substituted automatically per your glossary settings" — e.g., "residence permit" → "Aufenthaltstitel" (not "Wohnsitzerlaubnis")
**Narrative:** "Karen's domain glossary (ADR-005) ensures consistent legal terminology across 3 languages. The glossary is D1-backed and injected at runtime."

### Step 7: Search in German (SSE Streaming)

**Action:** `GET /api/v1/search/?q=Aufenthaltsrecht&language=de&gdpr_consent=demo`
**Expected:** SSE stream — `result` events with answer text, `source` events with citations, `done` event
**Narrative:** "Hindsight RAG retrieves from the indexed EU public corpus. The 3-layer prompt injection defense sanitizes retrieved context before it reaches the LLM. Query strings are hashed in logs (GDPR Art. 5 data minimisation)."

### Step 8: Open /compare — Document Comparison

**Action:** Navigate to `/compare` with two documents loaded
**Expected:** Side-by-side diff with amber highlighting on changed blocks; mode toggle (side-by-side / inline / source-only)
**Narrative:** "The diff engine is pure TypeScript — LCS-based, no external dependencies. DocumentComparison component handles accessibility with roving tabindex and ARIA live regions."

### Step 9: Audit Log / GDPR Evidence

**Action:** Show `docs/security/gdpr-compliance-report.md` summary table
**Expected:** 8/8 domains ✅ PASS — 0 blockers, 0 warnings
**Narrative:** "AuditLogMiddleware writes metadata-only entries to D1 (timestamp, method, path, duration, request hash — never document content). PII log sanitizer redacts query string values. GDPR Articles 5, 6, 7, 17, 25, 30 all verified."

---

## Testing & Quality Evidence (30 sec)

- **Backend:** 460 tests passing, 92% coverage, ruff + mypy clean
- **Frontend:** 43 Vitest tests, ESLint + Prettier clean, 9 static pages
- **Security:** 33 prompt injection tests (28 hardening + 5 adversarial)
- **GDPR:** 25 log sanitizer + input validation tests
- **Storybook:** 8 component stories with axe-core a11y enforcement
- **Playwright:** 10 E2E tests (5 viewer + 5 compare)
- **CI:** All gates green on every push to main

---

## Lessons Learned (30 sec)

1. **Pyodide constraints drive architecture** — no threading, no disk, no sentry-sdk. Custom forwarders for Sentry/Datadog using httpx only.
2. **AGPL open core (ADR-008)** — BabelDOC's AGPL is compatible with our AGPL community edition. HTTP boundary (ADR-012) prevents propagation.
3. **ß/SS case folding** — Python's `re.IGNORECASE` doesn't handle German ß→SS. Documented as a known limitation; `str.casefold()` is the correct approach.

---

## Demo-Day Fallback Plan

| Failure Mode                | Fallback Action                                                      |
| --------------------------- | -------------------------------------------------------------------- |
| API Worker cold start (>5s) | Pre-warm with `GET /health/` 30s before demo                         |
| Upload endpoint fails       | Use `demo-fallback.json` static render                               |
| Translation times out       | Show pre-recorded screenshot from `docs/demo/screenshots/`           |
| SSE search fails            | Show `demo-fallback.json` → `search` section                         |
| Viewer page blank           | Load `demo-fallback.json` → `translate` section manually             |
| Complete API failure        | Play pre-recorded screen capture (stored in `docs/demo/recordings/`) |

---

## Pre-Demo Checklist

- [ ] `GET /api/v1/health/pipeline` returns all "healthy"
- [ ] Sample PDF ready: `residence-permit-sample.pdf`
- [ ] `DEMO_MODE=true` set on backend
- [ ] Browser cache cleared
- [ ] `demo-fallback.json` accessible at `/demo-fallback.json`
- [ ] Pre-recorded screen capture available as backup
- [ ] Screen resolution: 1920×1080 (matches Playwright capture)
