# EvidenceEU — Security & GDPR Compliance Audit Report

**Date:** 2026-06-04
**Auditor:** AdaL (automated, reviewed by Mihai Chindriș)
**Codebase ref:** `main` branch, Sprint 1
**Scope:** `evidence-eu/backend/` — domains 1–7. Domain 8 pending (see stub below).

---

## Summary Table

| # | Domain | Status | Findings |
|---|--------|--------|----------|
| 1 | Ephemeral processing (GDPR NFR-04) | ⚠️ WARNING | 2 warnings |
| 2 | AI Gateway routing compliance | ⚠️ WARNING | 1 warning |
| 3 | GDPR consent middleware | 🔴 BLOCKER | 2 blockers |
| 4 | Feature flag gate security | ✅ PASS | — |
| 5 | Secrets hygiene | 🔴 BLOCKER | 2 blockers, 1 warning |
| 6 | Dependency license audit | ⚠️ WARNING | 1 warning (capstone unblocked — see ADR-008) |
| 7 | Input validation | ⚠️ WARNING | 1 warning |
| 8 | Translation pipeline — BabelDOC | ⏳ PENDING | Karen / #14 |

**Totals: 4 BLOCKERs · 7 WARNINGs · 3 PASSes**

> BLOCKERs must be resolved before final capstone submission.
> WARNINGs are non-blocking but should be addressed in the sprint they become active code.

---

## Domain 1 — Ephemeral Processing (GDPR NFR-04)

### Lifecycle trace: `file_bytes` through the stack

**`documents.py` (upload endpoint)**

```
file_bytes = await file.read()          # line 74 — heap only
_ocr = OCRService()                     # line 78
try:
    _ = _ocr                            # line 82 — Sprint 1: OCR not yet called
finally:
    del file_bytes                      # line 85 — explicit buffer release
```

- Sprint 1: OCR is not invoked; `file_bytes` is allocated and immediately deleted. ✅
- Sprint 2: when `_ocr.process(file_bytes, mime_type)` is wired in, the `try/finally` pattern
  correctly ensures deletion happens even on exception. ✅
- No disk write, no DB write, no logging of bytes at this layer. ✅

**`ocr_service.py` (OCR service)**

- `_process_mistral()`: `file_bytes` → `base64.b64encode()` → `data_uri` string, all in heap
  memory. Sent to Cloudflare AI Gateway over HTTPS. No disk write. ✅
- `_render_pdf_bytes_to_pil_images()`: `pdfium.PdfDocument(pdf_bytes)` loads entirely in RAM;
  the pypdfium2 docs confirm no tempfile is written for `bytes` input. ✅
- `_run_tesseract_sync()` (line 538): comment correctly notes that `pytesseract.image_to_string()`
  writes an internal temp file during processing but cleans it up automatically. This is a
  pytesseract implementation detail outside our control; no document bytes are written by our
  code. ✅
- `pdf_render_pages()` (line 233) and `extract()` (line 557): these accept a `Path` argument
  (legacy API). They call `file_path.read_bytes()` into a local variable and never re-persist
  it. ✅

**`rag_service.py` (RAG service)**

- `ingest()`: stores extracted *text chunks* (not raw file bytes) in Hindsight memory bank.
  This is intentional indexed storage, not accidental persistence of document content. ✅
- No `file_bytes` or `data_uri` variables appear anywhere in this file. ✅

### ⚠️ WARNING 1-A — Query string logged at INFO level
**File:** `backend/app/api/v1/endpoints/search.py`, line 110

```python
logger.exception("Upstream RAG error for q=%r: %s", q, exc)  # line 110
```

and `rag_service.py`, lines 248 and 274:

```python
logger.debug("Querying bank=%s q=%r top_k=%d", self._bank_id, q, top_k)   # line 248
logger.info("query returned %d/%d results for q=%r", len(results), ..., q) # line 274
```

The query string `q` may contain personal data (names, national ID numbers, document
references). Logging it at `INFO` or `exception` level means it appears in any log aggregation
service. Under GDPR Article 5(1)(c) (data minimisation), query text should not be stored in
operational logs unless explicitly consented to.

**Fix:** Downgrade `q` log emissions to `DEBUG` level or hash/truncate before logging:
```python
# Replace q=%r with q_hash=%.8s (first 8 chars of sha256)
import hashlib
q_hash = hashlib.sha256(q.encode()).hexdigest()[:8]
logger.info("query returned %d/%d results for q_hash=%s", ..., q_hash)
```

### ⚠️ WARNING 1-B — Naive future persistence risk in `documents.py`
**File:** `backend/app/api/v1/endpoints/documents.py`, line 79–85

The comment on line 80 says "Sprint 2: `_ocr.extract_from_bytes(file_bytes)`". When Sprint 2
wires the actual OCR call, `file_bytes` must remain inside the `try` block, and the `finally`
clause must not be removed. There is no test enforcing this invariant.

**Risk:** A developer adding a `logger.debug("Processing file: %s", file_bytes)` inside the
`try` block would serialize the entire document to logs. The `del file_bytes` only prevents
*lingering heap references*, not active logging.

**Fix (preventive):** Add a Sprint 2 integration test that asserts no call to `logging.Logger`
methods receives a `bytes` argument inside the upload handler. Add a code comment explicitly
marking the `del file_bytes` line as a GDPR requirement, not just a memory optimization.

---

## Domain 2 — AI Gateway Routing Compliance

### Audit result

All currently-implemented outbound LLM calls route through `get_gateway_url()`:

| Call site | File | Line | Gateway? |
|-----------|------|------|----------|
| Mistral OCR | `ocr_service.py` | 431 | ✅ `get_gateway_url("mistral", "v1/ocr")` |

Grep for direct provider URL string literals in `backend/app/`:
```
https://api.mistral.ai   — 0 matches
https://api.openai.com   — 0 matches
https://api.groq.com     — 0 matches
https://openrouter.ai    — 0 matches
```
✅ No hardcoded provider base URLs in source code.

`gateway.py` correctly constructs:
```
https://gateway.ai.cloudflare.com/v1/{account_id}/{gateway_id}/{provider}/{model}
```
reading `CLOUDFLARE_ACCOUNT_ID` / `CF_ACCOUNT_ID` and `CLOUDFLARE_GATEWAY_ID` /
`CF_AI_GATEWAY_ID` from env. ✅

The Hindsight client (`self._client.arecall()` / `self._client.aretain()`) calls
`HINDSIGHT_API_URL` (a self-hosted Docker service), which is correct — it is not an external
LLM provider and does not require AI Gateway routing. ✅

### ⚠️ WARNING 2-A — Sprint 2 LLM generate step has no gateway enforcement
**File:** `backend/app/services/rag_service.py`, lines 49–52 (RAGService `__init__` TODOs)

The `RAGService.search()` and `RAGService.stream_search()` methods are stubs. When Sprint 2
implements the LLM answer-generation step, it must call `get_gateway_url()` rather than
constructing provider URLs directly. There is currently no test or linter rule enforcing this.

**Fix:** Before merging the Sprint 2 RAG implementation PR, run:
```bash
grep -rn "https://api\." backend/app/ && echo "FAIL — direct provider URL found"
```
Add this as a CI step or a pre-commit hook.

---

## Domain 3 — GDPR Consent Middleware

### ⚠️🔴 BLOCKER 3-A — `GDPRConsentMiddleware` not applied
**File:** `backend/app/main.py`, lines 50–52

```python
# TODO: Sprint 1 — activate GDPR consent middleware
# from app.core.middleware import GDPRConsentMiddleware
# app.add_middleware(GDPRConsentMiddleware)
```

The middleware is commented out. Every request — including document uploads containing
personal data — proceeds without any GDPR consent verification. This violates GDPR Article
7 (conditions for consent) and the project's own NFR-04.

Furthermore, `GDPRConsentMiddleware.dispatch()` raises `NotImplementedError` (`middleware.py`
line 27), meaning that even if the lines were uncommented today, every request would return
HTTP 500.

**Required fix:**
1. Implement `GDPRConsentMiddleware.dispatch()`:
   - Read `X-GDPR-Consent` header.
   - Skip consent check for `/api/v1/health` and `/api/docs/*` / `/api/openapi.json`.
   - Return `HTTP 451 Unavailable For Legal Reasons` if header is absent or invalid.
2. Uncomment `app.add_middleware(GDPRConsentMiddleware)` in `main.py`.
3. Add a test asserting that `POST /api/v1/documents/` without `X-GDPR-Consent` returns 451.

### ⚠️🔴 BLOCKER 3-B — `AuditLogMiddleware` not applied; no GDPR Article 30 record
**File:** `backend/app/main.py`, lines 54–56

```python
# TODO: Sprint 2 — activate audit log middleware
# from app.core.middleware import AuditLogMiddleware
# app.add_middleware(AuditLogMiddleware)
```

No audit log entries are being written for any document operation. GDPR Article 30 requires
a record of processing activities. `AUDIT_LOG_ENABLED=true` is set in config but has no
effect while the middleware is commented out.

**Required fix (Sprint 2):**
1. Implement `AuditLogMiddleware.dispatch()` to write structured log entries to D1/SQLite.
2. Log entries must record **only**: timestamp, route path, file MIME type, target language,
   and a hashed/anonymised request identifier. **Never** log file content, extracted text,
   or the raw query string.
3. Uncomment `app.add_middleware(AuditLogMiddleware)` in `main.py`.
4. Add a test asserting that the log entry schema contains no `bytes` or document-text fields.

### Middleware bypass check

All routers are registered under `app.include_router(api_v1_router, prefix="/api/v1")`
(line 59). Since `add_middleware()` applies globally to all routes in FastAPI/Starlette,
once the middleware is activated it will cover every registered router with no bypass path. ✅

---

## Domain 4 — Feature Flag Gate Security

### Audit result: ✅ PASS

Feature flags in `config.py`:
```python
ENABLE_MATRIX_EXCHANGE: bool = False       # line 80
ENABLE_HEALTHCARE_PHASE2: bool = False     # line 81
ENABLE_FHIR_PARSING: bool = False          # line 82
```

`main.py` registers no Matrix or Healthcare routes at all in Sprint 1. There are no route
handlers that check these flags and conditionally execute logic — the guarded features simply
do not exist yet. No partial execution risk. ✅

`.env.example` (lines 62–64) and the actual `.env` confirm all three flags are `false`. ✅

**Note for Sprint 3:** When Matrix exchange routes are added, enforce the flag check as the
very first line of the endpoint handler (before any request parsing or service instantiation)
and return `HTTP 403 Forbidden` immediately:

```python
@router.post("/exchange")
async def exchange_document(...):
    if not settings.ENABLE_MATRIX_EXCHANGE:
        raise HTTPException(status_code=403, detail="Matrix exchange is not enabled.")
    # ... rest of handler
```

---

## Domain 5 — Secrets Hygiene

### ⚠️🔴 BLOCKER 5-A — Live Groq API key committed to `backend/.env.example`
**File:** `backend/.env.example`, lines 26 and 41

```
GROQ_API_KEY=REDACTED_ROTATED_KEY   # line 26
HINDSIGHT_LLM_API_KEY=REDACTED_ROTATED_KEY  # line 41
```

`.env.example` is tracked by git (`git ls-files` confirms). This means the key is in git
history and accessible to anyone with repository access (including `quantic-grader`).

**Required fix — immediate, before next push:**
1. Revoke the exposed key at [console.groq.com](https://console.groq.com) → API Keys → Delete.
2. Replace both occurrences in `.env.example` with placeholders:
   ```
   GROQ_API_KEY=gsk_your-groq-key-here
   HINDSIGHT_LLM_API_KEY=gsk_your-hindsight-groq-key-here
   ```
3. Scrub the key from git history (do NOT use `--path` alone — that deletes all other files):
   ```bash
   # Option A — git filter-repo (replace-text mode)
   printf 'REDACTED_ROTATED_KEY==>REDACTED_ROTATED\n' \
     > /tmp/secret_replacements.txt
   git filter-repo --replace-text /tmp/secret_replacements.txt --force

   # Option B — BFG Repo-Cleaner (easier)
   echo 'REDACTED_ROTATED_KEY' > /tmp/bfg_secrets.txt
   bfg --replace-text /tmp/bfg_secrets.txt
   git reflog expire --expire=now --all && git gc --prune=now --aggressive
   ```
   After either option: force-push all branches and notify all collaborators to re-clone.
4. Verify `backend/.env` (with the live key in use locally) is NOT in git index:
   ```bash
   git ls-files backend/.env   # must return empty
   ```
   Current state: `backend/.env` is not tracked. ✅

### ⚠️🔴 BLOCKER 5-B — Live Groq API key also present in `backend/.env`

`backend/.env` (not tracked by git) contains the same live key on lines 26 and 41. While
this file is not committed, the key is already compromised via `.env.example`. Rotate
immediately (see Blocker 5-A).

### ⚠️ WARNING 5-C — Weak default `APP_SECRET_KEY`
**File:** `backend/app/core/config.py`, line 22

```python
APP_SECRET_KEY: str = Field(
    default="change-me-in-production",
    ...
)
```

If `APP_SECRET_KEY` is not overridden via `.env` or Wrangler secrets, JWT tokens will be
signed with a well-known string. The default is acceptable for local dev but must be
rejected in production.

**Fix:** Add a startup validator:
```python
from pydantic import model_validator

@model_validator(mode="after")
def enforce_secret_key_in_prod(self) -> "Settings":
    if self.APP_ENV == "production" and self.APP_SECRET_KEY == "change-me-in-production":
        raise ValueError("APP_SECRET_KEY must be set to a secure random value in production.")
    return self
```

### `.gitignore` coverage check

| Pattern | Covered? |
|---------|----------|
| `backend/.env` | ✅ line 33 |
| `.env` (root) | ✅ line 30 |
| `.env.local` | ✅ line 31 (matches any depth) |
| `backend/.env.local` | ✅ via line 31 |
| `.env.*.local` | ✅ line 32 |

All sensitive env file patterns are covered. ✅

---

## Domain 6 — Dependency License Audit (ADR-006 follow-up)

### Full package inventory

| Package | Group | License | Status |
|---------|-------|---------|--------|
| fastapi | core | MIT | ✅ |
| uvicorn | core | BSD-3 | ✅ |
| pydantic | core | MIT | ✅ |
| pydantic-settings | core | MIT | ✅ |
| httpx | core | BSD-3 | ✅ |
| sse-starlette | core | BSD-3 | ✅ |
| python-multipart | core | Apache-2.0 | ✅ |
| python-jose[cryptography] | core | MIT | ✅ |
| passlib[bcrypt] | core | BSD | ✅ |
| langchain | rag | MIT | ✅ |
| langchain-community | rag | MIT | ✅ |
| langchain-openai | rag | MIT | ✅ |
| langchain-text-splitters | rag | MIT | ✅ |
| llama-index | rag | MIT | ✅ |
| chromadb | rag | Apache-2.0 | ✅ |
| sentence-transformers | rag | Apache-2.0 | ✅ |
| openai | rag | MIT | ✅ |
| hindsight-client | rag | Commercial/proprietary | ⚠️ Verify terms |
| beautifulsoup4 | rag | MIT | ✅ |
| tqdm | rag | MIT + MPL-2.0 | ✅ |
| pytesseract | ocr | Apache-2.0 | ✅ |
| Pillow | ocr | HPND (permissive) | ✅ |
| mistralai | ocr | Apache-2.0 | ✅ |
| **pypdfium2** | **ocr** | **Apache-2.0 / BSD-3** | ✅ ADR-006 compliant |
| pdf2image | ocr | MIT | ✅ |
| **BabelDOC** | **translation** | **AGPL-3.0** | ⚠️ WARNING (capstone OK — see ADR-008) |
| deep-translator | translation | MIT | ✅ |
| sqlmodel | database | MIT | ✅ |
| alembic | database | MIT | ✅ |
| aiosqlite | database | MIT | ✅ |
| workers-py | workers | Apache-2.0 | ✅ |
| pytest / pytest-asyncio / pytest-cov | dev | MIT | ✅ |
| ruff | dev | MIT | ✅ |
| mypy | dev | MIT | ✅ |

### ⚠️ WARNING 6-A — BabelDOC AGPL-3.0: capstone unblocked; commercial tier requires resolution
**File:** `backend/pyproject.toml`, line 60

```toml
[project.optional-dependencies]
translation = [
    "BabelDOC>=0.6.2",   # AGPL-3.0 per PyPI: https://pypi.org/project/BabelDOC/
    ...
]
```

**Status update (2026-06-04):** Two developments since the initial audit have changed the
classification from BLOCKER to WARNING for capstone purposes:

**1. BabelDOC upstream response (issue #595):**
> *"BabelDOC cannot provide a commercial license. It can only be based on AGPL. Brief reason:
> BabelDOC was developed based on a large amount of existing AGPL-licensed code, such as pdf2zh
> and pdfminer."* — `@awwaawwa` (BabelDOC maintainer, 2026-06-04)

A dual-licensing or commercial exception path from BabelDOC is **definitively closed**.

**2. ADR-008 (proposed, 2026-06-03) — Open Core with AGPL Shield:**
ADR-008 reframes the licensing strategy as an Open Core model where the community edition is
released under AGPL-3.0. Under this model, BabelDOC's AGPL license is **fully compatible**
with the community edition — no conflict. The capstone codebase operates entirely within the
community edition scope (no commercial SaaS distribution occurs during the capstone).

**What this means for the capstone:**
- ✅ BabelDOC in `pyproject.toml` is fine for capstone submission under ADR-008's AGPL community tier.
- ✅ `#14` (BabelDOC integration) can merge once ADR-008 is formally accepted by the team.
- ⚠️ **Post-capstone commercial SaaS** requires a BabelDOC alternative for the paid tier
  (since BabelDOC cannot grant a commercial exception). ADR-008 scopes this to a Sprint 2
  evaluation task (ClickUp 869dj9x2u): evaluate `docling` (MIT, IBM), `pdfminer.six` (MIT),
  or `reportlab` (BSD) as commercial-tier replacements.
- ⚠️ ADR-008 requires a **Contributor License Agreement (CLA)** before the repo is opened
  to external contributors — contributors must grant rights for commercial relicensing.

**Action required before #14 merges:**
- Team formally accepts ADR-008 (Sprint 3 discussion — ClickUp 869dja24c).
- Add `# AGPL-3.0: community edition only — see ADR-008` comment next to the BabelDOC line
  in `pyproject.toml` so the obligation is visible to future contributors.

> **Karen:** `#14` is unblocked for capstone purposes once the team accepts ADR-008.
> Complete Domain 8 of this report after `translation_service.py` lands.

### ⚠️ WARNING 6-B — `hindsight-client` license not publicly documented
The `hindsight-client` package (Vectorize Hindsight) is commercial. Confirm with Chris
Latimer that the free/evaluation tier permits use in a capstone submission and public GitHub
repository. Document the outcome in ADR-007 or a new ADR.

---

## Domain 7 — Input Validation

### Endpoint-by-endpoint review

**`POST /api/v1/documents/` (`documents.py`)**

- `file.content_type` validated against a `frozenset` before any processing (lines 63–71). ✅
- `target_lang` accepted as a raw `str` form field with no format enforcement (line 53). See
  Warning 7-A below.
- No shell commands, no file path construction, no SQL queries using user input. ✅

**`GET /api/v1/search/` (`search.py`)**

- `q: str` — free-form text, no injection vector in current code (passed to Hindsight via
  structured API client, not string-interpolated into a query). ✅
- `top_k: int = Query(5, ge=1, le=50)` — bounded integer, FastAPI enforces the range. ✅

**`GET /api/v1/documents/{document_id}` and `/download` (`documents.py`)**

- Both raise `NotImplementedError` in Sprint 1. When Sprint 2 implements D1 lookups, see
  Warning 7-A.

**`GET /api/v1/health` (`health.py`)**

- Returns static dict. No user input processed. ✅

### ⚠️ WARNING 7-A — `target_lang` and `document_id` unvalidated for Sprint 2 D1 queries
**File:** `backend/app/api/v1/endpoints/documents.py`, lines 53, 94, 102

`target_lang` (form field) and `document_id` (path param) are untyped `str` values. In
Sprint 1 these are harmless. When Sprint 2 wires them to D1/SQLite queries, they must not
be interpolated into SQL strings.

**Required fix in Sprint 2:**
1. Validate `target_lang` against an allowlist of supported ISO 639-1 codes:
   ```python
   _SUPPORTED_LANGS = frozenset({"en", "de", "fr"})
   if target_lang not in _SUPPORTED_LANGS:
       raise HTTPException(status_code=422, detail=f"Unsupported language: {target_lang}")
   ```
2. Validate `document_id` as a UUID:
   ```python
   from uuid import UUID
   try:
       UUID(document_id)
   except ValueError:
       raise HTTPException(status_code=422, detail="Invalid document ID format.")
   ```
3. Use parameterized queries exclusively — never `f"SELECT ... WHERE id = '{document_id}'"`.

---

## Translation Pipeline — GDPR Audit (Pending #14)

> ⏳ BabelDOC integration (#14) is not yet complete.
> Karen: complete this section once translation_service.py is implemented
> and #14 is merged.
>
> **Note before starting:** BabelDOC's AGPL-3.0 license is resolved for capstone scope via
> ADR-008 (Open Core / AGPL community edition). `#14` can merge once the team formally
> accepts ADR-008. See Domain 6 / Warning 6-A for the full picture.
>
> Review points when ready:
> - Confirm translated output is never written to disk or DB.
> - Confirm BabelDOC makes no outbound calls outside of `get_gateway_url()`
>   where LLM is involved.
> - Confirm glossary injection from D1 does not cache document content (ADR-005).
> - Confirm layout-preserved PDF is returned ephemerally with no
>   server-side copy retained.
> - Update the summary table row for this domain once complete.

---

## Prioritized Remediation List

The following items are ordered by severity and sprint dependency. All BLOCKERs must be
resolved before final capstone submission.

---

### 🔴 BLOCKER REM-1 — Rotate exposed Groq API key (Immediate)
**Files:** `backend/.env.example` lines 26, 41; `backend/.env` lines 26, 41

1. Go to [console.groq.com](https://console.groq.com) → API Keys → revoke
   `REDACTED_ROTATED_KEY`.
2. Generate a new key and store it in `backend/.env` only (never in `.env.example`).
3. In `backend/.env.example`, replace lines 26 and 41 with:
   ```
   GROQ_API_KEY=gsk_your-groq-key-here
   HINDSIGHT_LLM_API_KEY=gsk_your-hindsight-groq-key-here
   ```
4. Rewrite git history or accept that the key is compromised and rely solely on rotation.

---

### 🔴 BLOCKER REM-2 — Implement and activate `GDPRConsentMiddleware` (Sprint 1)
**File:** `backend/app/core/middleware.py` line 23; `backend/app/main.py` lines 50–52

Implement the middleware body and uncomment `app.add_middleware(GDPRConsentMiddleware)`.
See Domain 3 / Blocker 3-A for the full spec.

---

### 🔴 BLOCKER REM-3 — Implement and activate `AuditLogMiddleware` (Sprint 2)
**File:** `backend/app/core/middleware.py` line 36; `backend/app/main.py` lines 54–56

Implement D1-backed structured audit logging and uncomment `app.add_middleware(AuditLogMiddleware)`.
Log schema: `{timestamp, route, mime_type, target_lang, request_id_hash}` — no document content.
See Domain 3 / Blocker 3-B for the full spec.

---

### ⚠️ WARNING REM-4 — BabelDOC AGPL-3.0: finalize ADR-008 before commercial launch
**File:** `backend/pyproject.toml` line 60

For capstone: team formally accepts ADR-008 (Sprint 3). Add AGPL comment to `pyproject.toml`.
For post-capstone commercial tier: evaluate `docling` (MIT) or `pdfminer.six`+`reportlab` (MIT/BSD)
as BabelDOC replacements — BabelDOC maintainer confirmed no commercial license is available (#595).
See Domain 6 / Warning 6-A.

---

### ⚠️ WARNING REM-5 — Add production guard for `APP_SECRET_KEY` (Sprint 1)
**File:** `backend/app/core/config.py` line 22

Add a `@model_validator` that raises if `APP_ENV == "production"` and the key is the default
placeholder. See Domain 5 / Warning 5-C.

---

### ⚠️ WARNING REM-6 — Downgrade/hash query string in log calls (Sprint 2, before RAG goes live)
**Files:** `backend/app/api/v1/endpoints/search.py` line 110;
`backend/app/services/rag_service.py` lines 248, 274

Replace `q=%r` in log statements with a truncated hash. See Domain 1 / Warning 1-A.

---

### ⚠️ WARNING REM-7 — Validate `target_lang` and `document_id` before Sprint 2 D1 wiring
**File:** `backend/app/api/v1/endpoints/documents.py` lines 53, 94, 102

Add ISO 639-1 allowlist check for `target_lang`; validate `document_id` as UUID; use
parameterized queries exclusively. See Domain 7 / Warning 7-A.

---

### ⚠️ WARNING REM-8 — Add CI check for direct provider URL strings (Before Sprint 2 RAG PR)
Add a CI step that greps `backend/app/` for `https://api.` and fails if any match is found
outside of `gateway.py` and test files. See Domain 2 / Warning 2-A.

---

### ⚠️ WARNING REM-9 — Add Sprint 3 feature-flag enforcement pattern (Before Matrix routes added)
Before adding any Matrix or Healthcare route, establish the flag-check-first pattern and add a
test asserting the route returns 403 when the flag is `false`. See Domain 4 note.

---

*Report generated by AdaL · EvidenceEU Capstone · 2026-06-04*
