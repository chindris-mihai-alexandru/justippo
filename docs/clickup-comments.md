# ClickUp Comments — Sprint 2 Docs Review

## COMMENT 1 — Task `869dfdqah` → @Ahmed Hassan

**Subject:** Backend SRS review done — your FRs to verify

Mihai completed the backend slice of the SRS review. Here's what you need to check against your frontend components:

- **FR-01** (upload): verify the `POST /api/v1/documents/` response shape — `docs/demo/api-contract-v1.md §1` has exact fields
- **FR-08** (progress bar): upload wireframe states are documented in `docs/wireframes/backend-api-for-wireframes.md §1` — match your component to each state
- **FR-09** (side-by-side viewer): translation viewer data shapes in the wireframe doc §3

The SRS is on tag `v1.2-srs`. Review deadline: Jun 25 EOD.

---

## COMMENT 2 — Task `869dfdqah` → @Akira Dheena

**Subject:** NFR evidence gaps marked — your verification checklist

I've added `[EVIDENCE NEEDED]` markers to NFRs that lack test coverage. Your list:

- **NFR-01** (p95 ≤ 5s): needs k6/Locust run against `$LIVE_API_URL` — infra exists at `tests/benchmark/k6_search.js` and `tests/benchmark/locustfile.py`
- **NFR-02** (50 users, <1% err): needs `locust -u 50` production run
- **NFR-06** (WCAG): needs axe-core on deployed Pages URL
- **NFR-09** (CDN ≤3s): needs Datadog RUM screenshot post-deploy
- **NFR-10** (Matrix E2EE): manual verification Sprint 3

Tests already providing evidence (no action needed): `test_ocr_benchmark.py` (NFR-01 OCR), `test_translation_accuracy.py` (NFR-03), GDPR middleware (NFR-05). See `AGENTS.md → NFR Evidence Map` for canonical references.

Review deadline: Jun 25 EOD.

---

## COMMENT 3 — Task `869dexb14` → @Ahmed Hassan + @Karen Mariano

**Subject:** SSE block cleared — wireframe contract published

The SSE block is resolved. Backend API contract for wireframes is live at `docs/wireframes/backend-api-for-wireframes.md`.

**Ahmed** — three flows to wireframe:
1. Upload flow states: `backend-api-for-wireframes.md §1` (idle → uploading → processing → complete → error)
2. SSE search hook: `backend-api-for-wireframes.md §2` — full `useSearchSSE()` hook with EventSource cleanup for App Router
3. Translation viewer: `backend-api-for-wireframes.md §3` — plain text viewer with glossary badge

**Karen** — DE scenario ownership:
- Section 4 of the wireframe contract is your spec — DE document example, ä/ö/ü/ß rendering, glossary enforcement validation
- The `glossary_terms_applied` badge (teal/green) shows term count; tooltip explains glossary enforcement

Mihai's concrete deliverable: `docs/demo/api-contract-v1.md` is the data shape source of truth — wireframe doc references it by section number (DRY). Sprint 2 mid-point check-in: Jun 25.
