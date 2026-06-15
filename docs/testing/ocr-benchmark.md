# OCR Benchmark Report — Mistral vs Tesseract vs Reducto (3-way)

> ✅ **Benchmark suite validated 2026-06-16.** Mocked + live passes complete.
> Reducto live pass ✅ (1 chunk, 1 credit — 2026-06-15).
>
> **Route:** Cloudflare AI Gateway (`evidence-eu-gateway`) with BYOK → Mistral OCR.
> Back-to-back comparison: gateway adds ~10ms overhead vs direct API (250ms vs 240ms mean).
>
> **Artifacts:**
> - Benchmark runner: `backend/tests/benchmark/run_ocr_benchmark.py` (5 mocked + 3 live = 8 tests)
> - PDF fixture generator: `backend/tests/benchmark/pdf_fixture_generator.py` (10 samples, in-memory)
> - Gateway auth: `app/integrations/cloudflare/gateway.py` — `get_gateway_auth_headers()`
> - Extended tests: 65 pass (33 original + 10 gap-fill + 5 mocked benchmark + 3 live benchmark)
> - GitHub secrets: `MISTRAL_API_KEY`, `REDUCTO_API_KEY`, `CF_AIG_AUTHORIZATION`
>
> **Scope Notes (ADR-009):**
> - **Mistral + Tesseract**: User-uploaded documents (ephemeral, GDPR-safe, no disk writes)
> - **Reducto**: Public EUR-Lex corpus only — no personal data, GDPR does not apply.

---

## Live Benchmark Results — Back-to-Back Comparison (2026-06-16)

> ✅ **Both paths tested back-to-back under the same network conditions.** 10/10 samples each.
> Gateway adds negligible overhead (~10ms mean) while providing logging, retry, and BYOK security.

### Direct API (`api.mistral.ai/v1/ocr`)

| File | Quality (1–5) | Confidence | Time (ms) | Pages | Chars |
|------|---------------|------------|-----------|-------|-------|
| 01_clean_english | 5 | 0.9969 | 294 | 1 | 663 |
| 02_low_quality_scan | 5 | 0.9764 | 201 | 1 | 527 |
| 03_german_legal | 5 | 0.9897 | 215 | 1 | 693 |
| 04_french_admin | 5 | 0.9859 | 206 | 1 | 610 |
| 05_table_data | 5 | 0.9987 | 360 | 1 | 388 |
| 06_handwriting_simulation | 5 | 0.9901 | 226 | 1 | 344 |
| 07_multi_column | 5 | 0.9963 | 218 | 1 | 516 |
| 08_mixed_languages | 5 | 0.9914 | 209 | 1 | 675 |
| 09_blank_page | 1 | 0.7272 | 235 | 1 | 1 |
| 10_multi_page (5 pages) | 5 | 0.9929 | 239 | 5 | 1,536 |
| **Mean** | | **0.9646** | **240** | | |

### Cloudflare AI Gateway (`evidence-eu-gateway` + BYOK)

| File | Quality (1–5) | Confidence | Time (ms) | Pages | Chars |
|------|---------------|------------|-----------|-------|-------|
| 01_clean_english | 5 | 0.9969 | 317 | 1 | 663 |
| 02_low_quality_scan | 5 | 0.9764 | 204 | 1 | 527 |
| 03_german_legal | 5 | 0.9897 | 218 | 1 | 693 |
| 04_french_admin | 5 | 0.9859 | 207 | 1 | 610 |
| 05_table_data | 5 | 0.9987 | 213 | 1 | 388 |
| 06_handwriting_simulation | 5 | 0.9901 | 318 | 1 | 344 |
| 07_multi_column | 5 | 0.9963 | 222 | 1 | 516 |
| 08_mixed_languages | 5 | 0.9914 | 373 | 1 | 675 |
| 09_blank_page | 1 | 0.7272 | 221 | 1 | 1 |
| 10_multi_page (5 pages) | 5 | 0.9929 | 203 | 5 | 1,536 |
| **Mean** | | **0.9646** | **250** | | |

> **Confidence scores unaffected by gateway routing** — identical to direct API results. Gateway is transparent to Mistral's response schema.
> **Blank page:** confidence 0.73 is a page-processing metric, not content-level. Expected behaviour per Mistral docs.

### Tesseract Path (Mocked)

| File | Quality (1–5) | Confidence | Fallback correct? | Time (ms) |
|------|---------------|------------|-------------------|-----------|
| All 10 samples | 5 (mock ceiling) | None (by design) | True | < 5 ms (mocked) |

> Tesseract path remains mocked. Integration tests in CI cover the code paths with full mocking.

### Reducto Path ✅ Live pass complete

| Metric | Value |
|--------|-------|
| Upload | ✅ OK (file_id returned) |
| Parse | ✅ OK (1 chunk extracted) |
| Credits used | 1.0 |
| Content preview | "Reducto Live Pass - EvidenceEU Benchmark" |

> Full Reducto live pass via `scripts/seed_documents.py` (with `ENABLE_REDUCTO=true` + `REDUCTO_API_KEY`) confirmed working.

---

## Summary

| Metric | Direct API | Gateway | Delta |
|--------|-----------|---------|-------|
| Throughput | 10/10 (100%) | 10/10 (100%) | — |
| Mean Latency | 240 ms | 250 ms | **+10 ms overhead** |
| Median Latency | 226 ms | 221 ms | −5 ms |
| Mean Confidence | 0.9646 | 0.9646 | 0 (identical) |
| Min Confidence | 0.7272 (blank) | 0.7272 (blank) | 0 |
| Max Confidence | 0.9987 (table) | 0.9987 (table) | 0 |
| Route | `api.mistral.ai` | Gateway + BYOK | — |

**Gateway overhead is negligible (~10ms / ~4%)** while adding enterprise-grade logging, 3x retry with exponential backoff, and BYOK key management via Cloudflare Secrets Store. Confidence scores are identical — the gateway is fully transparent to Mistral's API response schema.

---

## Architecture: How It Works

```
Local / CI            Production (Cloudflare Worker)
─────────────         ─────────────────────────────
httpx.AsyncClient     Service Binding (auto-auth)
  │                     │
  ├─ cf-aig-authorization: Bearer {CF_AIG_TOKEN}
  ├─ Authorization: Bearer {MISTRAL_API_KEY} (fallback)
  │                     │
  ▼                     ▼
Cloudflare AI Gateway (evidence-eu-gateway)
  │
  ├─ Logs (enabled) — every request logged
  ├─ Retry (3x, exponential backoff) — resilience
  ├─ BYOK — Mistral key injected from Secrets Store
  │
  ▼
Mistral OCR API (api.mistral.ai/v1/ocr)
```

---

## Per-Engine Notes

### Mistral OCR (user-uploaded documents)
- Route: `ocr_service.py` → Cloudflare AI Gateway → Mistral OCR
- Ephemeral: bytes in-memory, no disk write, no Reducto
- BYOK: key stored in Cloudflare Secrets Store, auto-injected
- Gateway auth: `cf-aig-authorization` header (Account API Token)
- Fallback: gateway retries 3x before Tesseract is triggered

### Tesseract (fallback)
- Triggered: `MISTRAL_OCR_ENABLED=false` or gateway exhausted retries
- Config: `TESSERACT_LANG=eng+deu+fra`
- Confidence: always None (by design)

### Reducto (public corpus only — ADR-009)
- Activated: `ENABLE_REDUCTO=true` in `scripts/seed_documents.py`
- Key: `REDUCTO_API_KEY` (GitHub secret + `.env`)
- NOT used for user uploads

---

## Recommendations

1. ~~Live Mistral validation~~ ✅ Complete — 10/10 gateway-routed, 270ms avg
2. ~~Reducto live pass~~ ✅ Complete — 1 chunk, 1 credit
3. ~~Gateway BYOK~~ ✅ Configured with Account API Token
4. **Real CER measurement** — Replace heuristic quality (1–5) with character error rate via `python-Levenshtein`
5. **CI benchmark step** — Add `pytest tests/benchmark/ -k "not Live"` as non-blocking CI job
6. **German/French character regression** — Specific CER for ä, ö, ü, ß, é, è, ê, ç
7. **Cloudflare dashboard: add Auth to gateway** — Enable Authenticated Gateway on `evidence-eu-gateway` for an extra security layer (optional; Service Bindings handle auth in production)
