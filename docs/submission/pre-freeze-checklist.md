# EvidenceEU — Pre-Freeze Checklist
**Status:** 🔄 IN PROGRESS — updated incrementally as sprints close
**Hard deadline:** July 12, 2026
**Owner:** Mihai (PO/lead dev)
**Last updated:** 2026-07-10

> **Canonical status lives elsewhere.** For the live sprint/issue status and submission
> artifacts, `docs/planning/sprints/sprint-3-final.md` and `docs/submission/manifest.md` are
> the source of truth (Sprint 3 complete, `v1.0.0` tagged 2026-06-27). This checklist is the
> final pre-freeze verification pass; the sprint sign-off table at the bottom has been
> reconciled to match those canonical docs. Operational checkboxes above remain unticked until
> personally verified during the final pass — do not tick speculatively.

---

## How to use this
Tick items as they become verifiable. Do not mark complete speculatively.
The final pass of this checklist runs the week of July 7–12 before tagging `v1.0.0-capstone`.

---

## 1. CI / Quality Gates

- [ ] All GitHub Actions jobs passing on `main` (no red checks)
  - [ ] Backend: `ruff` lint → `mypy` → `pytest ≥ 70% coverage`
  - [ ] Frontend: `eslint` → `prettier` → `vitest` → `next build`
- [ ] `ENABLE_MATRIX_EXCHANGE = false` in all committed config (flip to `true` only if #23 is fully tested)
- [ ] `ENABLE_HEALTHCARE = false` in all committed config (Phase 2 — not in capstone scope)
- [ ] No `.env` files committed — verify: `git ls-files | grep '\.env'` returns empty
- [ ] `.gitignore` covers `.env`, `.env.*`, `*.secret`, `wrangler.toml` secrets

---

## 2. Documentation

- [ ] All 18 ADRs present in `docs/adr/`:
  - [ ] ADR-001 (RAG vector database strategy)
  - [ ] ADR-002 (BabelDOC translation engine)
  - [ ] ADR-003 (Matrix protocol for secure exchange)
  - [ ] ADR-004 (Cloudflare-first infra)
  - [ ] ADR-005 (domain glossary & terminology)
  - [ ] ADR-006 (PDF extraction — license-driven choice)
  - [ ] ADR-007 (memory/RAG layer — Hindsight single-vendor discipline)
  - [ ] ADR-008 (licensing strategy — open core with AGPL shield)
  - [ ] ADR-009 (Reducto for public corpus vs in-house OCR for user uploads — GDPR boundary)
  - [ ] ADR-010 (BAML type-safe LLM generation — glossary only + AdalFlow offline prompt optimization)
  - [ ] ADR-011 (UI testing strategy — Storybook 8.6 + Chromatic TurboSnap + Vitest boundary)
  - [ ] ADR-012 (BabelDOC sidecar runtime — AGPL isolation via HTTP boundary)
  - [ ] ADR-013 (Release tagging strategy — pre-1.0 semver per sprint)
  - [ ] ADR-014 (Defer AdaL SDK & Cloud Agents — in-house backend sufficient)
  - [ ] ADR-015 (Translation model replacement — Apertus 8B replaces m2m100 post-capstone)
  - [ ] ADR-016 (Hindsight hosting strategy — managed Cloud, reversible to BYOC)
  - [ ] ADR-017 (Capstone MVP operating envelope — scope and submission constraints)
  - [ ] ADR-018 (Matrix authentication — `matrix.org` homeserver as user store)
- [ ] `docs/security/gdpr-compliance-report.md` exists with **no BLOCKER findings**
- [ ] `docs/requirements.md` reviewed and merged — closes GitHub issue #40
- [ ] `docs/design-and-testing.md` complete with traceability matrix appended — closes GitHub issue #27
- [ ] `docs/submission/pre-freeze-checklist.md` — this file, all items ticked ✅

---

## 3. GitHub Issues

- [ ] All Sprint 1 issues closed (or explicitly deferred with a reason comment)
- [ ] All Sprint 2 issues closed (or explicitly deferred with a reason comment)
- [ ] All Sprint 3 issues closed (or explicitly deferred with a reason comment)
- [ ] Any deferred items have a comment explaining why and that they are post-capstone
- [ ] `sync-notion-to-github.yml` has propagated all closures to Notion board
  - Notion board: https://interesting-crawdad-5e0.notion.site/38cbf1cf330681b484d0c68d7fc9505c?v=38cbf1cf330680d3b7db000c67ca4e8d

---

## 4. Submission Artifacts

- [ ] **Demo video**: 15–20 min, all 4 members on camera, government-issued ID visible
  - Covers: upload flow, OCR + translation, SSE query, Matrix exchange (if #23 done), multilingual index
  - Video link: _(paste here before submission)_
- [ ] **GitHub repo** shared with `quantic-grader`
  - Settings → Collaborators → Add → `quantic-grader`
- [ ] **Notion board URL** included in submission form:
  https://interesting-crawdad-5e0.notion.site/38cbf1cf330681b484d0c68d7fc9505c?v=38cbf1cf330680d3b7db000c67ca4e8d
- [ ] **Design & Testing doc** link included in submission form
- [ ] Submission form filled and submitted before **23:59 July 12, 2026**

---

## 5. Code Freeze

- [ ] Final squash commit to `main`:
  ```
  chore: code freeze — capstone submission v1.0.0 [AI-assisted: AdaL]
  ```
- [ ] Tag the submission commit:
  ```bash
  git tag -a v1.0.0-capstone -m "Capstone submission — July 12 2026"
  git push origin v1.0.0-capstone
  ```
- [ ] GitHub issue `[SUBMISSION] Capstone freeze notice` opened after tagging
- [ ] Repo description updated to include submission status

---

## Known Deferred Items (update as sprints close)

| Item | Reason | Issue |
|------|--------|-------|
| BabelDOC translation validation | Depends on Karen's #14 landing | #25 |
| _(add more as they arise)_ | | |

---

## Sprint Completion Sign-off

| Sprint | Dates | Status |
|--------|-------|--------|
| Sprint 1 | May 18 – Jun 14 | ✅ Complete |
| Sprint 2 | Jun 15 – Jun 28 | ✅ Complete |
| Sprint 3 | Jun 29 – Jul 12 | ✅ Complete (`v1.0.0` tagged 2026-06-27; see `sprint-3-final.md`) |

> Reconciled 2026-07-10 to match `docs/planning/sprints/sprint-3-final.md`. Remaining open items
> before final close are tracked there: demo video recording (#29) and Quantic dashboard
> submission (#30).
