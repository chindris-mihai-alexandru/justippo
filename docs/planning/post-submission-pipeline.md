# Post-Submission Translation Pipeline — Custom Build

**Date:** 2026-06-26
**Author:** Mihai Chindriș
**Status:** Planning (post-capstone)
**Purpose:** Replace BabelDOC sidecar for the commercial tier with a fully-owned, license-clean pipeline.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ Custom Layout-Preserving Translation Pipeline               │
│                                                             │
│ 1. pypdfium2 (Apache-2.0) — PDF → layout-aware text blocks │
│ 2. DocLayout-YOLO or LayoutLMv3 — structural detection     │
│ 3. Mistral Small / Gemma 2 (Apache-2.0) — translation      │
│ 4. Layout reconstruction (custom code) — text → PDF        │
│                                                             │
│ All components: Apache-2.0 or MIT — zero licensing hassles  │
└─────────────────────────────────────────────────────────────┘
```

---

## Component Selection

### PDF Parsing & Layout Extraction

| Component | License | Role |
|-----------|---------|------|
| pypdfium2 | Apache-2.0 | Already in stack; PDF → text blocks with coordinates |
| DocLayout-YOLO | Apache-2.0 | Structural detection (headers, tables, figures, paragraphs) |
| LayoutLMv3 | MIT | Alternative to DocLayout-YOLO; Microsoft Research |

### Translation Engine

| Model | License | Quality (EN/DE/FR) | Notes |
|-------|---------|-------------------|-------|
| **Mistral Small** | Apache-2.0 ✅ | Excellent | Self-hostable, fast, best EU language support |
| **Gemma 2** | Apache-2.0 ✅ | Excellent | Google, competitive quality |
| **Qwen 2.5** | Apache-2.0 ✅ | Very strong | Alibaba, strong multilingual |
| Tower (Unbabel) | Research ⚠️ | SOTA for translation | May not be commercial-safe |
| NLLB-200 (Meta) | CC-BY-NC ❌ | Good low-resource, mediocre EU | Non-commercial — unusable |
| NLLB-200 distilled | CC-BY-NC ❌ | Worse than full | Same license problem |

**Decision:** Mistral Small or Gemma 2 — both Apache-2.0, both excellent for EN/DE/FR.

### Why LLMs Beat NMT (NLLB/m2m100) for EU Languages

1. **Context awareness:** LLMs understand document context (legal terminology, cross-references)
2. **Quality:** Dramatically outperform NLLB for high-resource EU languages
3. **Glossary integration:** Same sandwich pattern already in `TranslationService` works natively
4. **Fine-tuning:** Can specialize on EU legal domain corpus
5. **License:** Apache-2.0 vs CC-BY-NC (commercial-safe)

### PDF Reconstruction

| Library | License | Approach |
|---------|---------|----------|
| reportlab | BSD | High-level PDF generation; mature |
| fpdf2 | LGPL-2.1 | Lightweight, good for simple layouts |
| pypdfium2 | Apache-2.0 | Low-level content stream manipulation |

**Approach:** Extract text block coordinates → translate per-block → reconstruct using
reportlab (BSD) for complex layouts or direct pypdfium2 manipulation for simpler cases.

---

## Layout Reconstruction Strategy

The core challenge: putting translated text back into the PDF layout correctly.

### Approach (inspired by BabelDOC IR pattern, independently implemented)

1. **Extract** text blocks with bounding boxes (pypdfium2)
2. **Classify** block types via DocLayout-YOLO (header, paragraph, table, caption, figure)
3. **Translate** each block with context window (preceding/following blocks for coherence)
4. **Reflow** translated text into original bounding boxes:
   - Auto-adjust font size if text expands (DE is ~30% longer than EN)
   - Preserve alignment, font family, color
   - Handle overflow via intelligent line breaking
5. **Reconstruct** PDF with reportlab or pypdfium2 content stream editing

### Estimated Effort

- Layout extraction + classification: ~1 week (pypdfium2 + YOLO already available)
- Translation integration: ~3 days (reuse existing `TranslationService` sandwich pattern)
- Layout reconstruction v1: ~2 weeks (hardest part — text reflow + font handling)
- Polish + edge cases: ~1 week

**Total: ~4-5 weeks for production v1**

---

## Licensing Summary

| Component | License | Commercial Use |
|-----------|---------|---------------|
| pypdfium2 | Apache-2.0 | ✅ Unrestricted |
| DocLayout-YOLO | Apache-2.0 | ✅ Unrestricted |
| Mistral Small | Apache-2.0 | ✅ Unrestricted |
| Gemma 2 | Apache-2.0 | ✅ Unrestricted |
| reportlab | BSD | ✅ Unrestricted |
| Custom code | Our copyright | ✅ Any license we choose |

**Zero licensing hassles. Full control. Best quality.**
