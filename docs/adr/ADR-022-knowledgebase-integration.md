# ADR-022: KnowledgeBase Integration Strategy

**Date:** 2026-07-21

**Status:** Accepted

**Extends:** ADR-006, ADR-007

---

## Context

EvidenceEU's capstone deliverable includes 55 EUR-Lex seed documents across 6 topic areas, but the product has no topic-level navigation, no document clustering, no entity extraction, and no knowledge graph. Users (especially Karen's cross-border migrant persona) have no way to explore *what* documents exist or *how* they relate to each other — only keyword search and translation.

The [KnowledgeBase](https://github.com/browndp3/papers_analysis) project (Dan Browne, [`papers_analysis/`](https://github.com/browndp3/papers_analysis)) demonstrates a complete research paper analysis pipeline: PDF extraction, metadata enrichment, SPECTER2 embedding, HDBSCAN+BERTopic clustering, REBEL knowledge graph construction, Ward dendrogram hierarchy, and Sigma.js/3D-force-graph visualisation. EvidenceEU can inherit the *architecture* without copying the *code* (AGPL licensing, PyTorch dependency, and CF edge constraints prevent direct porting).

Separately, the [Linus](https://github.com/browndp3/linus) project demonstrates architectural patterns that apply directly to EvidenceEU's next iteration: DEC-0059 (grounding gate for citation enforcement), DEC-0060 (loud degradation healthz), and DEC-0061 (per-tool network policy).

## Component Decision Table

| Component | Source | Verdict | Mechanism | Rationale |
|-----------|--------|---------|-----------|-----------|
| PyMuPDF extraction | KB `extract.py` | ❌ Skip | — | AGPL-3.0-or-later hard stop (ADR-006). EvidenceEU already uses pypdfium2 + OCR. |
| SPECTER2 embedding | KB `vectorize.py` | ⚠️ Adapt | `@cf/google/embeddinggemma-300m` on CF Workers AI | SPECTER2 requires PyTorch (non-functional in Pyodide). EmbeddingGemma is multilingual, 308M params, native on CF edge. Swap model ID, keep KB's embedding-chunking architecture. |
| HDBSCAN+BERTopic clustering | KB `cluster.py` | ✅ Integrate | Offline Python script (`scripts/cluster_corpus.py`) | Runs on host, uses BGE-base/EmbeddingGemma via httpx to CF Workers AI. Replaces SPECTER2 with edge-compatible model. BERTopic's c-TF-IDF topic representation is preserved. |
| REBEL knowledge graph | KB `knowledge_graph.py` | ❌ Defer | — | Requires PyTorch GPU (~1.5 GB). Post-capstone as Modal sidecar. |
| spaCy NER (legal) | KB pattern • KB `graph.py` • KB `metadata.py` | ✅ Integrate | `scripts/extract_entities.py` using spaCy multilingual pipeline | Legal NER on public EUR-Lex corpus only (GDPR safe). Three-language parallel pipeline (en/de/fr). Extracted entities feed D1 `entities`/`document_entities` tables. |
| Sigma.js/3D viewer | KB `visualize.py` | ✅ Integrate | Static HTML served from `/static/graph/` | Near-zero effort. KB generates HTML; EvidenceEU adapts CDN version string and document URL format. |
| Ward dendrogram | KB `cluster.py` (three-level hierarchy) | ✅ Integrate | Offline script same as clustering | KB's fine/mid/broad hierarchy maps to `c_taxonomy_embedding_id + 1, 2, 3`. EvidenceEU's 6 topic areas become the `broad` level. |
| Hindsight memory RAG | EvidenceEU existing | ✅ Extend | Graph-augmented retrieval in `rag_service.py` | Add entity-based reranking before LLM call. Linus DEC-0059 grounding gate pattern ensures citations from graph context. |
| Linus DEC-0059 grounding gate | Linus `0059-grounding-gate-output-surface.md` | ⚠️ Adapt pattern | Inject after retrieval, before LLM | EvidenceEU's existing `format_sources` is a simpler version. Add citation-enforcement gate that refuses to generate if no source supports the claim. |
| Linus DEC-0060 loud healthz | Linus `0060-loud-health-degradation.md` | ⚠️ Adapt pattern | Add `degraded` to `GET /api/v1/health/` response | None of EvidenceEU's dependencies have degraded states yet, but NER pipeline result staleness can be one. |
| Linus DEC-0061 network policy | Linus `0061-network-policy-framework.md` | ✅ Integrate concept | Document-only; post-capstone code change | Per-tool egress policy aligns with GDPR consent scope. Documented in ADR as future work. |
| Linus five-layer memory pillar | Linus `ARCHITECTURE.md` | ✅ Map to existing | D1=session+episodic, KV=intra-step, Vectorize=semantic | EvidenceEU already has all three stores. No code change needed — the mapping is architectural alignment. |

## DRY Audit

| Pattern in KB | Pattern in EvidenceEU | Duplicate? | Action |
|---------------|----------------------|------------|--------|
| `extract.py` → PyMuPDF | `services/document_processor.py` → pypdfium2 | ❌ No (different libs, different licenses) | Nothing |
| `vectorize.py` → SPECTER2 | None yet | ⚠️ Will add | New script uses EmbeddingGemma via httpx; no KB code copied |
| `cluster.py` → HDBSCAN+BERTopic | None | ⚠️ Will add | New script; c-TF-IDF from BERTopic library, not KB code |
| `visualize.py` → Sigma.js CDN | `frontend/public/` could serve | ⚠️ Will add | Template string differs; no KB HTML copied |
| `metadata.py` → PDF metadata extraction | `services/document_processor.py` does same | ✅ Both do same thing | EvidenceEU's implementation is separate; keep both |
| `graph.py` → citation graph | None | ⚠️ Will add | New Sigma.js rendering; structure inspired but no code copied |

**No KB source file is copied into EvidenceEU.** Every adaptation is a fresh implementation that follows KB's architectural pattern but uses EvidenceEU's dependencies (httpx, CF Workers AI, D1, spaCy).

## Decision

### Embedding model: EmbeddingGemma-300m

Replace KnowledgeBase's SPECTER2 with `@cf/google/embeddinggemma-300m` on Cloudflare Workers AI:

- **Multilingual:** Covers EN/DE/FR natively (SPECTER2 is English-only)
- **Edge-native:** No sidecar, no PyTorch, no Modal
- **Available:** On CF Workers AI since Sep 2025
- **Params:** 308M (embeddings), 2.6B total — good accuracy/compute tradeoff
- **Dim:** 768 (same as SPECTER2) — no schema change needed in existing Vectorize indexes

Fallback for offline clustering: `@cf/baai/bge-base-en-v1.5` when CF gateway unreachable (the cluster script runs on host and can reach CF AI Gateway or fall back to a local model).

### Clustering: Offline BERTopic

Run `scripts/cluster_corpus.py` as part of `make seed` (alongside `scripts/seed_documents.py`):

1. Fetch all 55 seed documents from D1
2. Embed each via CF Workers AI (EmbeddingGemma-300m)
3. Reduce dimensionality (UMAP)
4. Cluster (HDBSCAN: `min_cluster_size=2`, `min_samples=1`, `cluster_selection_method='leaf'` for small corpus)
5. Topic representation (c-TF-IDF) per cluster
6. Three-level hierarchy: `fine` (HDBSCAN leaf clusters), `mid` (merge threshold 0.4), `broad` (6 existing topic areas)
7. Write cluster assignments to D1 `document_clusters` table

### Knowledge graph: NER-only (capstone scope)

Run `scripts/extract_entities.py` as part of `make seed`:

1. Load document text from D1
2. Run spaCy `en_core_web_lg` + `de_core_news_lg` + `fr_core_news_lg` pipelines
3. Extract: PERSON, ORG, GPE, LAW (custom), DATE, MISC (custom legal entities)
4. Resolve co-references within document (simple string matching)
5. Write to D1 `entities` + `document_entities` tables

REBEL triple extraction is deferred to post-capstone.

### Viewer: Sigma.js static graph

Generate `frontend/public/graph/index.html` via `scripts/build_graph_view.py`:

1. Read cluster assignments + document similarity matrix from D1
2. Write a self-contained `.html` with Sigma.js CDN
3. Force-directed layout: documents as nodes (coloured by cluster, sized by centrality)
4. Edges for cosine similarity > 0.7

### Graph-augmented RAG

Extend `rag_service.py` to:

1. Detect entity mentions in user query (via simple regex from D1 entity list)
2. Fetch related documents from D1 entity graph
3. Inject as additional context before the LLM call
4. Enforce citations: only allow claims that are grounded in at least one source document (Linus DEC-0059 grounding gate pattern)

### Cluster Explorer dashboard widget

Add `frontend/src/components/dashboard/ClusterCards/` — a new section on the dashboard page showing topic clusters as cards with document count, top terms, and a link to filtered search.

## Implications

### Positive

- **Topic navigation** — users can browse "Freedom of Movement" or "Social Security" without knowing the exact search term
- **Entity-aware search** — "DG Home" or "Commission Regulation 883/2004" triggers graph expansion
- **Citation trust** — grounding gate ensures no hallucinated citations (Karen's "library search result" complaint)
- **Visual exploration** — Sigma.js graph makes corpus relationships visible
- **All offline** — clustering and NER run once at seed time, not on user-request path; no NFR-01 impact

### Negative

- spaCy models add ~500 MB to dev environment (not deployed to CF Worker)
- cluster quality depends on corpus size (55 docs is small for BERTopic; tuning required)
- EmbeddingGemma calls from host to CF Workers AI require internet at seed time

### Neutral

- D1 gets three new tables: `document_clusters`, `entities`, `document_entities`
- Cluster labels are static until re-seed; dynamic re-clustering is future work
- Sigma.js viewer loads in <2s for 55 nodes; degradation point at ~1000 docs

## Dependencies

- `bertopic`, `umap-learn`, `hdbscan` (pip, host only — not added to `pyproject.toml`)
- `spacy` + `en_core_web_lg`, `de_core_news_lg`, `fr_core_news_lg` (host only)
- `sentence-transformers` (host only, for offline fallback embedding)
- `httpx` (already in `pyproject.toml` — used for CF Workers AI calls)

All offline dependencies are listed in `requirements-offline.txt` (new file). They are NEVER added to `pyproject.toml` because they must not install in the Cloudflare Worker.

## Future work (post-capstone)

- REBEL triple extraction as Modal sidecar
- Dynamic user-upload clustering (GDPR boundary — requires differential privacy)
- Real-time NER on uploaded documents
- Dynamic cluster re-computation on corpus change
