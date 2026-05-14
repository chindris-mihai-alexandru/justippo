# ADR-002: Document Translation Engine — BabelDOC

**Date:** 2026-05-14
**Status:** Accepted
**Author:** Mihai Chindriș

## Context

Document layout preservation during translation is the core technical differentiator of EvidenceEU. Generic translation APIs (DeepL, Google Translate) handle text but destroy PDF structure — tables collapse, columns overflow, signatures lose position.

## Decision

Use **BabelDOC** (`pip install BabelDOC`) as the primary translation engine. BabelDOC uses DocLayout-YOLO for layout analysis, preserving tables, columns, headers, and signatures during translation.

Fallback chain: `BabelDOC → DeepL API → LLM-based translation`

## Alternatives Considered

| Option | Rejected Because |
|--------|-----------------|
| DeepL API | Breaks document layout; text-only output |
| Google Translate | Same layout problem; privacy concerns for GDPR |
| Custom fine-tuned model | Out of scope for capstone timeline |
| Doclingo / BelinDoc | Evaluate in Sprint 2 as potential replacements |

## Consequences

- BabelDOC is pip-installable (v0.6.2 on PyPI as of May 2026) — no custom Docker layer needed
- German (`deu`) and French (`fra`) Tesseract language packs installed in backend Dockerfile for OCR fallback
- Translation quality for bureaucratic/legal documents must be validated with real German administrative PDFs in Sprint 2
- Evaluate Doclingo and BelinDoc in Sprint 2 as more production-ready alternatives
