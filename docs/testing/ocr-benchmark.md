# OCR Benchmark Report — Mistral vs Tesseract vs Reducto (3-way)

> ⏳ Implementation complete. Benchmark validation pending Karen + Akira (#15, #37).
> Karen + Akira: run the validation pass below once the OCR service is deployed
> and fill in the results table.
>
> Validation instructions:
> - Use the 10 scanned PDFs in `tests/fixtures/ocr-samples/` (add samples
>   if the directory is empty — mix of clean scans, low-quality scans,
>   and handwritten text recommended).
> - Run each through all three paths explicitly:
>     1. **Mistral OCR** — primary in `ocr_service.py`
>     2. **Tesseract fallback** — triggered when Mistral is unavailable/configured off
>     3. **Reducto** — `ENABLE_REDUCTO=true` in `scripts/seed_documents.py`; NOT used for user uploads
> - Record: file name | path used | extracted text quality (1–5) |
>   confidence score | correct fallback triggered? | time (ms).
> - Add a summary row: overall accuracy %, average latency per path.
> - Flag any file where no path produces usable output.
>
> ## Scope Notes (ADR-009)
>
> - **Mistral + Tesseract**: User-uploaded documents (ephemeral, GDPR-safe, no disk writes)
> - **Reducto**: Public EUR-Lex corpus only — no personal data, GDPR does not apply.
>   Standard tier (US-hosted, no ZDR) is acceptable here.
>   EU residency + ZDR assumed via Growth/Enterprise key configuration.
>
> ## Results Table
>
> | File | Path | Quality (1–5) | Confidence | Fallback correct? | Time (ms) |
> |------|------|---------------|------------|-------------------|-----------|
> | _pending_ | Mistral | | | | |
> | _pending_ | Tesseract | | | | |
> | _pending_ | Reducto | | | | |
>
> ## Summary
>
> - Mistral accuracy: _pending_
> - Tesseract accuracy: _pending_
> - Reducto accuracy: _pending_
> - Avg Mistral latency: _pending_
> - Avg Tesseract latency: _pending_
> - Avg Reducto latency: _pending_
> - Files with no usable output: _pending_
>
> ## Per-Engine Notes
>
> ### Mistral OCR (user-uploaded documents)
> - Route: `POST /api/v1/documents/` → `ocr_service.py` → Mistral OCR API
> - Ephemeral: bytes in-memory only, no disk write, no Reducto involved
>
> ### Tesseract (fallback for user uploads)
> - Triggered when: `MISTRAL_OCR_ENABLED=false` or Mistral API unavailable
> - Config: `TESSERACT_LANG` env var (default: `eng+deu+fra`)
> - Language packs: `eng`, `deu`, `fra` installed in backend Docker image
>
> ### Reducto (public corpus only — ADR-009)
> - Activated via: `ENABLE_REDUCTO=true` in `scripts/seed_documents.py`
> - NOT used for user uploads — see `backend/app/services/ocr_service.py`
> - `chunk_mode: variable` produces 750-1250 char chunks (RAG-optimized)
> - Returns bounding boxes + per-block confidence (`high`/`low`)
> - Credits: ~1-3 per page at Standard tier; ~165-495 total for EN+DE+FR corpus

# ── KAREN + AKIRA PICK UP FROM HERE ────────────────────────────────────
# Run the 3-way benchmark. Update the results table and summary above.
# Then update the Design & Testing document (#27) with findings.
# ──────────────────────────────────────────────────────────────────────
