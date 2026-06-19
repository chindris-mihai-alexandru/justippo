# EvidenceEU — Demo API Contract v1

**Author:** Mihai Chindriș (Backend)  
**Audience:** Ahmed Hassan (Frontend), Karen Mariano (Translation QA)  
**Date:** 2026-06-19  
**Status:** LIVE — Sprint 2 actual shapes documented below. Enriched SSE schema (Sprint 3 target) marked separately.

---

## Overview

The demo flow exercises the complete document intelligence pipeline:

```
Upload + OCR → Translation → SSE Search
```

**Live Worker URL:** `https://evidence-eu-worker.mc146.workers.dev`  
**Required header:** `X-GDPR-Consent: demo` (or query param `?gdpr_consent=demo` for SSE)

---

## Section 1: Upload + OCR

### `POST /api/v1/documents/`

Uploads a document, runs OCR, and returns extracted text.

**Request:**
```
Content-Type: multipart/form-data
X-GDPR-Consent: demo

Fields:
  file: <binary PDF/image>  (max 10 MB for demo)
  target_lang: <str>        (ISO 639-1 — accepted in Sprint 2, wired in Sprint 3)
```

**Response (200):**
```json
{
  "doc_id": "uuid-v4",
  "status": "processed",
  "ephemeral": true,
  "page_count": 2,
  "pages": [
    {"page": 1, "text": "Full extracted text...", "confidence": 0.92},
    {"page": 2, "text": "Continued text...", "confidence": 0.88}
  ]
}
```

**Error envelope (4xx/5xx):**
```json
{
  "detail": "OCR extraction failed: <exception message>"
}
```
> Sprint 2 uses FastAPI's default error envelope (`"detail": "..."`). A structured envelope with `error_code` + `retryable` is a Sprint 3 target. Frontend: detect error by non-2xx status, show `detail` in banner. For SSE errors mid-stream, see §3 error event schema below.

**Expected latencies:**
| Scenario | Latency |
|----------|---------|
| Warm Worker, 1-page PDF | 2–4s |
| Cold start + 1-page PDF | 5–8s |
| 3-page scanned PDF | 6–12s |

**Demo limit:** Files > 10 MB are rejected with `413 Payload Too Large`.

---

## Section 2: Translation

### `POST /api/v1/translate/`

Translates extracted text between supported languages (EN/DE/FR). Accepts OCR pages from a prior upload or runs on empty content (stub mode).

**Request:**
```json
{
  "document_id": "uuid-from-upload",
  "source_language": "en",
  "target_language": "de",
  "preserve_layout": true,
  "pages": [
    {"page": 1, "text": "The residence permit is valid for five years."}
  ]
}
```

The `pages` array is optional. Omit to run in stub mode (empty result) for demo fallback.

**Response (200):**
```json
{
  "job_id": "uuid-v4",
  "status": "done",
  "translated_pages": [
    {
      "page": 1,
      "text": "Die Aufenthaltserlaubnis ist fünf Jahre gültig."
    }
  ],
  "error": null,
  "download_url": null
}
```

**Glossary enforcement note:** `glossary_terms_applied` count is not in the actual response schema in Sprint 2. Karen should verify glossary enforcement by comparing raw m2m100 output vs post-glossary output via the pipeline health check.

**Expected latencies:**
| Input size | Latency (warm) | Latency (cold) |
|-----------|----------------|----------------|
| < 100 words | 1–2s | 4–6s |
| 100–500 words | 2–4s | 5–8s |
| 500+ words (chunked) | 4–8s | 8–14s |

**Chunking behavior (demo mode):**
- Texts > 2000 characters are truncated (configurable via `DEMO_MAX_CHARS`).
- Truncation is signalled internally via `job.output_path = "truncated"` in the service, but **is NOT surfaced in the Sprint 2 API response** (no `truncated` field in `TranslationResponse`).
- The translated output ends with `[truncated for demo]`.
- This prevents m2m100 timeouts during live presentation.
- **Sprint 3 target:** add `truncated: bool` to `TranslationResponse` for frontend banner.

**Known limitation:** m2m100-1.2b does not preserve table formatting or column layout. Translated text is returned as flowing paragraphs.

**Glossary enforcement:** After m2m100 translation, known terms (e.g., "residence permit" → "Aufenthaltstitel") are post-edited using the glossary service.

---

## Section 3: SSE Search

### `GET /api/v1/search/?q={query}&top_k={n}`

Streams search results as Server-Sent Events. Uses `gdpr_consent` query param (or `X-GDPR-Consent` header) per middleware — the `EventSource` browser API cannot send custom headers, so SSE clients MUST use `?gdpr_consent=demo`.

**Sprint 2 params:**
| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `q` | string | Yes | — | Natural-language query in any EU language |
| `top_k` | int | No | 5 | Max results (1–50) |

> **Sprint 2 gap:** `lang` param is NOT accepted by the endpoint. The `HindsightRAGService.query()` hardcodes `lang="en"`. The `lang` parameter is described in the Sprint 3 enriched contract below. For Sprint 2, Ahmed's hook hardcodes `"en"` for the RAG query; detected language from upload is used for display only.

**SSE Event Schema (Sprint 2 — actual):**

Each event is a JSON object on the `data:` line. Sprint 2 uses a flat schema from HindsightRAGService; Sprint 3 targets an enriched format with `sequence` fields and separate `citation` events (see Enriched Contract below).

> **Keepalive:** During the RAG query phase (1–15s), SSE comment lines (`: ping`) are emitted every 10 seconds to prevent proxy timeouts. Format matches FastAPI's built-in `EventSourceResponse` convention for easy future upgrade. EventSource ignores comment lines, so no client-side handling needed. Once results start flowing, data events are frequent enough that no keepalive is emitted.

```
event: result
data: {"id": "chunk-uuid", "text": "Relevant document excerpt...", "type": "world", "chunk_id": "chunk-001", "entities": [], "rank": 1}

event: done
data: [DONE]
```

**Error event (mid-stream):**
```
event: error
data: {"message": "RAG search timed out. The backend service may be starting up or unresponsive."}
```

**SSE Event Schema (Sprint 3 — enriched target):**

The enriched format adds `sequence` for dedup, separate `citation` events, and structured `done`/`error` envelopes. The endpoint also gains a `lang` parameter:

```
GET /api/v1/search/?q=Aufenthaltstitel%20verlängern&lang=de&gdpr_consent=demo&top_k=5
```

```
event: result
data: {"type": "result", "data": {"title": "...", "snippet": "...", "score": 0.87, "document_id": "..."}, "sequence": 1}

event: citation
data: {"type": "citation", "data": {"source": "EU Directive 2003/109/EC", "page": 3, "relevance": 0.91}, "sequence": 2}

event: done
data: {"type": "done", "data": {"total_results": 5, "processing_time_ms": 1200}, "sequence": 3}

event: error
data: {"type": "error", "data": {"error_code": "RAG_TIMEOUT", "message": "Vector search timed out", "retryable": true}, "sequence": 4}
```

**Connection behavior:**
| Parameter | Value |
|-----------|-------|
| Keep-alive mechanism | SSE comment line (`: ping`) every 10s during the RAG query wait phase (FastAPI-compatible format for future EventSourceResponse upgrade) |
| `Connection: keep-alive` header | **NOT set** — prohibited in HTTP/2 (Safari refuses responses). Cloudflare Workers speaks HTTP/2 by default. HTTP/1.1 already defaults to persistent connections. |
| Cloudflare 524 timeout | 100s of no data |
| Recommended client timeout | 30s for first event |
| Max response duration | Unlimited (CF Workers) |

**Reconnect guidance for Ahmed's frontend (Sprint 2):**
1. Use `EventSource` with `withCredentials: false`. Append `?gdpr_consent=demo` to the URL.
2. If connection drops (no `done` event received), retry after 2s with exponential backoff (max 3 retries).
3. Sprint 2 events have no `sequence` field — deduplication is not needed.
4. Sprint 3: track `sequence` numbers for dedup on reconnect.
5. On `error` event, close connection and retry the full query.

**Example: Full EN→DE query response (Sprint 2):**

Request (Sprint 2):
```
GET /api/v1/search/?q=Aufenthaltstitel%20verlängern&gdpr_consent=demo&top_k=5
```

Response stream:
```
event: result
data: {"id": "chunk-abc", "text": "Die Verlängerung eines Aufenthaltstitels richtet sich nach §8 AufenthG...", "type": "world", "chunk_id": "chunk-abc", "entities": [], "rank": 1}

event: done
data: [DONE]
```

---

## Section 4: Demo Failure Modes + Fallback

### 4.1 Cold Start

**What happens:** First request to an idle Cloudflare Worker takes 2–5s extra before any response (V8 isolate spin-up + Pyodide/WASM initialization).

**Mitigation implemented:**
- `DemoWarmupMiddleware` detects cold starts and adds `X-Cold-Start: true` header to the response.
- Cold-start latency is logged separately so it doesn't pollute p95 metrics.
- **Pre-demo warm-up:** Hit `GET /api/v1/health/` 30s before presenting to warm the Worker.
- The pipeline health endpoint (`GET /api/v1/health/pipeline`) confirms all components are responsive.

**Ahmed's responsibility:** Fire a health check on page load; show a "Connecting..." spinner until 200.

### 4.2 m2m100 Timeout

**What happens:** Large texts (> 2000 chars) can exceed m2m100's processing window, returning a 504 or hanging.

**Mitigation implemented:**
- Demo mode truncates input at `DEMO_MAX_CHARS` (default: 2000 characters).
- Truncation is signalled by `[truncated for demo]` appended to the text (no `truncated` field in Sprint 2 response — see §2 above).
- Error response if timeout still occurs:
```json
{
  "error_code": "TRANSLATION_TIMEOUT",
  "message": "Translation exceeded 30s timeout. Input was too large.",
  "retryable": false
}
```

**Ahmed's responsibility:** Show truncation notice in the UI when `truncated: true`.

### 4.3 SSE Connection Drop

**What happens:** Browser SSE connections can drop silently (network change, Cloudflare edge restart, laptop sleep).

**Server-side behavior:**
- FastAPI sends a keep-alive comment (`: ping`) every 15 seconds.
- If the generator completes, a `done` event is always the final event.
- If the server errors mid-stream, an `error` event is sent before closing.

**Ahmed's responsibility:**
- Implement `EventSource.onerror` handler with retry logic (max 3 retries, 2s backoff).
- If no `done` event received within 30s of last event, assume connection dropped and retry.
- Show "Connection lost, retrying..." in the UI during reconnect.

### 4.4 Recorded Fallback

**If the live API fails mid-demo:**
- A pre-recorded screen capture of the full demo flow is stored at: `docs/demo/recordings/` (placeholder — to be recorded during dry run).
- Ahmed prepares a static JSON fixture at `frontend/public/demo-fallback.json` that the frontend can render without API calls.
- Karen validates the recorded output matches expected translation quality.

---

## Appendix: Quick Reference

| Endpoint | Method | Auth | Cold Start | Warm p95 |
|----------|--------|------|-----------|----------|
| `/api/v1/health/` | GET | None | 1–3s | <100ms |
| `/api/v1/health/pipeline` | GET | None | 2–5s | <500ms |
| `/api/v1/documents/` | POST | GDPR | 5–8s | 2–4s |
| `/api/v1/translate/` | POST | GDPR | 5–8s | 2–4s |
| `/api/v1/search/` | GET | GDPR (query param) | 3–6s | 1–2s |
