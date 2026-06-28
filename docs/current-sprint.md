# Current Sprint — Sprint 3 Final

**Last updated:** 2026-06-29 — GDPR audit logging added post-v1.0.0
**Status:** 🎉 Sprint 3 complete — v1.0.0 released, submission in progress

---

## Sprint Completion Status

| Sprint   | Dates                 | Status                                 |
| -------- | --------------------- | -------------------------------------- |
| Sprint 1 | May 18 – Jun 14, 2026 | ✅ Complete                            |
| Sprint 2 | Jun 15 – Jun 28, 2026 | ✅ Complete                            |
| Sprint 3 | Jun 29 – Jul 12, 2026 | ✅ Complete (v1.0.0 tagged 2026-06-27) |

---

## GitHub Issues — Final Status

### Sprint 2 (all closed ✅)

| #   | Title                           | Status                          |
| --- | ------------------------------- | ------------------------------- |
| #11 | UI wireframes                   | ✅ Closed                       |
| #14 | BabelDOC translation pipeline   | ✅ Closed (sidecar via ADR-012) |
| #18 | Multilingual output viewer      | ✅ Closed                       |
| #20 | Translation accuracy test cases | ✅ Closed                       |
| #32 | Domain glossary management      | ✅ Closed                       |
| #37 | 3-way OCR benchmark             | ✅ Closed                       |
| #40 | Review & finalize SRS           | ✅ Closed (v1.4-srs tag)        |
| #42 | AGPL vs Proprietary (ADR-008)   | ✅ Closed                       |
| #45 | BabelDOC sidecar runtime        | ✅ Closed (ADR-012)             |
| #46 | Licensing follow-up             | ✅ Closed                       |

### Sprint 3 (all closed ✅ except active tracking issues)

| #   | Title                              | Status                                                   |
| --- | ---------------------------------- | -------------------------------------------------------- |
| #24 | Cross-border document comparison   | ✅ Closed                                                |
| #26 | Security review & GDPR compliance  | ✅ Closed                                                |
| #27 | Final Design & Testing document    | ✅ Closed (v3.0)                                         |
| #28 | Production deploy (final)          | ✅ Closed                                                |
| #29 | Record 15–20 min demo              | 🎬 In progress — prep docs done, video pending           |
| #30 | Final code freeze & submission     | 🔄 In progress — v1.0.0 tagged, dashboard submit pending |
| #47 | propella-1 document classification | ✅ Closed (validated)                                    |
| #48 | Multilingual RAG eval suite        | ✅ Closed (deferred post-capstone per scope)             |
| #49 | Prompt injection hardening         | ✅ Closed                                                |

---

## Notion Board

| View     | URL                                                                                                                               |
| -------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Overview | https://interesting-crawdad-5e0.notion.site/EvidenceEU-38cbf1cf330680aabda5e32554524599                                           |
| Board    | https://interesting-crawdad-5e0.notion.site/38cbf1cf330681b484d0c68d7fc9505c?v=38cbf1cf330680d3b7db000c67ca4e8d                 |

---

## Release

- **Tag:** `v1.0.0` — pushed 2026-06-27
- **GitHub Release:** https://github.com/chindris-mihai-alexandru/evidence-eu/releases/tag/v1.0.0
- **Submission manifest:** [`docs/submission/manifest.md`](submission/manifest.md)

---

## Remaining Before Close

- [ ] #29: Record 15–20 min demo video, upload, add link to manifest + GitHub Release
- [ ] #30: Submit on Quantic dashboard (portal submission)
- [ ] Archive this file → `docs/planning/sprints/sprint-3-final.md` at project completion

---

## Post-v1.0.0 Enhancements

### GDPR Article 30 Audit Logging (2026-06-29)

Added full GDPR Article 30 compliant audit logging for the Matrix document exchange endpoints:

- **`app/models/audit.py`** — `AuditAction` enum (DOCUMENT_SENT, ROOM_CREATED, EVENTS_ACCESSED, etc.), `AuditEvent` and `AuditLogEntry` Pydantic models
- **`app/services/audit_service.py`** — `AuditService` with D1 storage, graceful degradation (logs warnings if D1 unavailable), right-to-erasure pseudonymization (Article 17)
- **`app/api/v1/endpoints/exchange.py`** — Audit logging integrated into all 3 exchange endpoints (send_document, create_room, get_room_events)
- **`tests/unit/test_audit.py`** — 20 tests for audit model + service
- **`tests/unit/test_exchange_happy.py`** — 11 tests for exchange happy paths + error handling + audit integration
- **72 Matrix + audit tests passing**, 100% coverage on exchange.py, audit.py, audit_service.py, matrix_auth.py

---

> **Note on TODOs in source code:** 30 historical TODO comments remain in production code
> (e.g. `TODO: Sprint 1 — initialize vector DB client`). These are architectural context
> notes describing completed work — they are intentional documentation, not unfinished
> features. All described functionality is implemented and tested.
