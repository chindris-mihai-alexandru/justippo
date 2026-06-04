# OCR Benchmark Report

> ⏳ Implementation complete. Benchmark validation pending Akira (#15).
> Akira: run the validation pass below once the OCR service is deployed
> and fill in the results table.
>
> Validation instructions:
> - Use the 10 scanned PDFs in `tests/fixtures/ocr-samples/` (add samples
>   if the directory is empty — mix of clean scans, low-quality scans,
>   and handwritten text recommended).
> - Run each through both Mistral and Tesseract paths explicitly.
> - Record: file name | path used | extracted text quality (1–5) |
>   confidence score | correct fallback triggered? | time (ms).
> - Add a summary row: overall Mistral accuracy %, overall Tesseract
>   accuracy %, average latency per path.
> - Flag any file where neither path produces usable output.
>
> ## Results Table
> | File | Path | Quality (1–5) | Confidence | Fallback correct? | Time (ms) |
> |------|------|---------------|------------|-------------------|-----------|
> | _pending_ | | | | | |
>
> ## Summary
> - Mistral accuracy: _pending_
> - Tesseract accuracy: _pending_
> - Avg Mistral latency: _pending_
> - Avg Tesseract latency: _pending_
> - Files with no usable output: _pending_

# ── MIHAI STOPS HERE ──────────────────────────────────────────────────
# Akira picks up from this file. Resume this task together only if
# benchmark results reveal implementation bugs that need fixing.
# ──────────────────────────────────────────────────────────────────────
