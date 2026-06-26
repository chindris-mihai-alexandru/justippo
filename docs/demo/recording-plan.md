# EvidenceEU — Capstone Demo Recording Plan

**Issue:** #29
**Duration:** 15–20 minutes (target: 17 min)
**Format:** Screen recording + webcam overlay (team on camera for intro/outro)
**Script reference:** [`docs/demo/demo-script.md`](demo-script.md) (DRY — this plan adds timing + fallbacks)

---

## Minute-by-Minute Recording Plan

| Time        | Segment                                  | Speaker                    | On Screen                                                                                                                                                  | Fallback if Live Fails                                                                                          |
| ----------- | ---------------------------------------- | -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| 00:00–01:00 | **Title card + team intro**              | Mihai                      | Slide: "EvidenceEU — MSSE Capstone" + webcam (Mihai, Karen, Ahmed — names, roles, valid ID visible)                                                        | N/A (pre-recorded)                                                                                              |
| 01:00–02:30 | **Problem statement**                    | Mihai                      | Slide: "40M+ cross-border migrants; broken tools; 3-pillar solution"                                                                                       | N/A (slides)                                                                                                    |
| 02:30–04:00 | **Architecture walkthrough**             | Mihai                      | Architecture diagram from `docs/diagrams/` + 30-sec ADR highlights (ADR-004 edge-native, ADR-008 AGPL, ADR-012 HTTP boundary)                              | N/A (slides)                                                                                                    |
| 04:00–05:30 | **Live: health check + upload**          | Mihai                      | Browser: `GET /api/v1/health/pipeline` → all healthy. Then `POST /api/v1/documents/` with EUR-Lex PDF                                                      | Use `demo-fallback.json` → `upload` section; show static JSON in browser devtools                               |
| 05:30–07:30 | **Live: OCR + EN→DE translation**        | Karen                      | Browser: OCR result (extracted text, confidence). Then `POST /api/v1/translate/` with `target_language: "de"`. Point out glossary terms (Aufenthaltstitel) | Show pre-cached screenshot `docs/demo/screenshots/02-viewer.png` + `demo-fallback.json` → `translation` section |
| 07:30–09:00 | **Live: /viewer — side-by-side**         | Ahmed                      | Browser: `/viewer` page — left panel EN original (`lang="en"`), right panel DE translation (`lang="de"`). Point out `role="document"` ARIA                 | Use Storybook `Viewer/DocumentPanel/GermanTranslation` story as fallback                                        |
| 09:00–10:30 | **Live: German search (SSE)**            | Mihai                      | Browser: `/search` page — type "Aufenthaltsrecht" in German → SSE streaming results with citations                                                         | Show `demo-fallback.json` → `search_result` section; or pre-recorded search screenshot                          |
| 10:30–11:30 | **Live: /compare — document comparison** | Ahmed                      | Browser: `/compare` page — two documents side-by-side with amber diff highlighting. Toggle to "Inline" mode                                                | Use Storybook `Compare/CompareView/TwoDifferentDocs` story                                                      |
| 11:30–12:30 | **Testing evidence**                     | Akira (voiceover or slide) | GitHub Actions CI page: green badges, 460 tests, 92% coverage, 43 Vitest, 23 E2E                                                                           | Pre-screenshot of CI green run                                                                                  |
| 12:30–13:30 | **Security + GDPR**                      | Mihai                      | Slide: 3-layer prompt injection defense diagram + GDPR 8/8 ✅ table. Quick demo: `curl` without `X-GDPR-Consent` → 451                                     | Pre-screenshot of GDPR compliance report summary table                                                          |
| 13:30–14:30 | **Performance evidence**                 | Mihai                      | Slide: k6/Locust results — p95 TTFB < 2000ms, success rate > 95%                                                                                           | Pre-screenshot of `docs/testing/performance-report.md`                                                          |
| 14:30–16:00 | **Lessons learned + Phase 2**            | Mihai                      | Slide: Pyodide constraints, AGPL open core, ß/SS case folding. Phase 2: healthcare (EHDS), BabelDOC layout preservation, custom translation pipeline       | N/A (slides)                                                                                                    |
| 16:00–17:00 | **Wrap-up + Q&A buffer**                 | All                        | Team on camera: closing statement. "Thank you" + contact info                                                                                              | N/A                                                                                                             |

---

## Speaker Assignments

| Person             | Role           | Segments                                                                                     |
| ------------------ | -------------- | -------------------------------------------------------------------------------------------- |
| **Mihai Chindriș** | PO/Backend     | Intro, problem, architecture, health/upload, search, security, performance, lessons, wrap-up |
| **Karen Mariano**  | Translation/UX | OCR + translation segment (glossary terms, German quality)                                   |
| **Ahmed Hassan**   | Frontend       | /viewer + /compare segments (UI walkthrough)                                                 |
| **Akira Dheena**   | QA/Docs        | Testing evidence segment (voiceover or pre-recorded slide)                                   |

---

## Pre-Recording Checklist

- [ ] All team members present with valid ID
- [ ] Browser cache cleared, devtools closed
- [ ] `GET /api/v1/health/pipeline` returns all healthy
- [ ] `DEMO_MODE=true` set on backend
- [ ] Sample PDF downloaded from EUR-Lex (see recording-setup.md)
- [ ] `demo-fallback.json` accessible at `/demo-fallback.json`
- [ ] Pre-cached screenshots in `docs/demo/screenshots/`
- [ ] Microphone test passed (no echo)
- [ ] Screen resolution: 1920×1080
- [ ] Recording software tested (5-sec test clip)

---

## Post-Recording Checklist

- [ ] Video duration is 15–20 minutes
- [ ] All required team members visible with valid ID
- [ ] No credentials or API tokens visible on screen
- [ ] No real user documents shown (only EUR-Lex public domain)
- [ ] Video uploaded to submission portal
- [ ] Access permissions validated (instructor can view)
- [ ] Video link added to `docs/design-and-testing.md` §1
- [ ] Video link added to GitHub Release v1.0.0 notes
