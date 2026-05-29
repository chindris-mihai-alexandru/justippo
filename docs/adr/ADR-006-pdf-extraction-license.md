# ADR-006: PDF Extraction Library — License-Driven Choice

**Date:** 2026-05-29
**Status:** Investigated — escalated (see Findings). Direct-dependency swap alone is INSUFFICIENT. (GitHub #41)
**Deciders:** Mihai Chindriș, team
**Context source:** Surfaced during collaboration talks with [Dan Browne](https://github.com/dbrowneup) (KnowledgeBase / Linus), who independently hit the same AGPL friction.

---

## Context

EvidenceEU currently depends on **PyMuPDF** (`pymupdf>=1.24.0`, in the `ocr` optional-dependency group) for PDF text extraction.

PyMuPDF is licensed under **AGPL-3.0-or-later**. The AGPL's network-use clause (Section 13) means that for a **network-served web application** — exactly what EvidenceEU is — the source-disclosure obligation extends to the *entire combined work*, not just modifications to PyMuPDF itself.

This was a non-issue while EvidenceEU was framed purely as a graded capstone. **It becomes a blocker now that the team intends to pursue EvidenceEU as a startup after submission** (commercial / potentially closed-source product, EU launch). Continuing to build on PyMuPDF accrues technical debt that is expensive to unwind later, because PDF extraction sits at the bottom of the document pipeline.

---

## Findings (2026-05-30 — BabelDOC dependency investigation, GitHub #41)

Investigated via PyPI metadata API (`pypi.org/pypi/BabelDOC/json`, v0.6.2). Two decisive results:

1. **BabelDOC hard-depends on `pymupdf>=1.25.1`** — confirmed in `requires_dist`. Removing our *direct* `pymupdf` dependency does NOT remove PyMuPDF from the product; it still arrives transitively through our core translation engine.
2. **BabelDOC is itself licensed AGPL-3.0** (PyPI `license_expression: "AGPL-3.0"`). So the translation engine is a *second, independent* AGPL surface — even a PyMuPDF swap leaves an AGPL component at the heart of the product.

**Net effect:** for a network-served commercial product, the AGPL exposure is driven primarily by **BabelDOC itself**, not just PyMuPDF. The pypdfium2 swap remains worth doing (it removes one AGPL surface and is low-cost), but it is **not sufficient** on its own. This escalates to **ADR-002 (translation engine)**.

**Important scope note:** For the **capstone itself** (graded academic deliverable, not distributed/commercialized), AGPL creates **no friction** — there is no distribution or network-service-for-third-parties trigger that forces source disclosure in a school project. This is strictly a **pre-commercialization** concern for the startup phase.

---

## Decision

Migrate away from PyMuPDF to a **permissively licensed** PDF extraction library, AND treat the translation-engine license as a separate pre-commercialization decision (ADR-002):

1. ~~**Investigate first:** whether BabelDOC transitively depends on PyMuPDF.~~ ✅ **DONE — it does (and BabelDOC is itself AGPL). See Findings.**

2. **Primary target (direct dep):** **`pypdfium2`** (Apache-2.0 / BSD-3-Clause) — an ABI-level binding to Google's PDFium. Fast, high-quality text extraction, liberally licensed. This is the path most license-conscious RAG stacks have adopted. Removes the *direct* PyMuPDF surface.

3. **Fallback for tables/layout:** `pdfplumber` (MIT) if richer table extraction is needed.

4. **Poppler / `pdf2image` posture:** `pdf2image` shells out to the Poppler CLI (GPLv2) as a *separate process* (arm's-length invocation, not linked). This is materially lower risk than a linked AGPL library, but should be documented and, ideally, made optional.

---

## Alternatives Considered

| Option | License | Verdict |
|--------|---------|---------|
| **Keep PyMuPDF** | AGPL-3.0 | ❌ Incompatible with a future commercial/closed product served over a network |
| **PyMuPDF commercial license** | Paid | ❌ Unjustifiable cost for a student team; only revisit if pypdfium2 quality proves inadequate |
| **`pypdfium2`** | Apache-2.0 / BSD-3 | ✅ **Chosen** — permissive, fast, strong extraction quality |
| **`pdfplumber`** | MIT | ✅ Fallback for table-heavy documents; pure-Python, slower at scale |
| **`pypdf`** | BSD | 🟡 Viable, permissive, but extraction quality below pypdfium2 for complex layouts |

---

## Consequences

- **Positive:** Clears the largest licensing obstacle to commercializing EvidenceEU. Keeps the future grant / closed-source path open.
- **Positive:** Aligns EvidenceEU with Dan's KnowledgeBase if he migrates too — a concrete, mutual contribution-back opportunity.
- **Negative / Risk:** If BabelDOC hard-depends on PyMuPDF, the translation-engine decision (ADR-002) must be revisited — a larger blast radius. The #41 investigation resolves this.
- **Neutral:** Minor API differences between PyMuPDF (`fitz`) and pypdfium2; isolated to `app/services/ocr_service.py`.

---

## Related

- [ADR-002](ADR-002-translation-babeldoc.md) — BabelDOC translation engine (potential transitive PyMuPDF source)
- GitHub Issue: #41 — Migration + BabelDOC investigation
- Backend dependency: `backend/pyproject.toml` (`ocr` group)
