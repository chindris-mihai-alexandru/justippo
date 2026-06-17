"""
RAG Service — Multilingual Retrieval-Augmented Generation (Sprint 1)

Responsibilities:
- Accept natural-language queries in any EU language
- Embed the query using a multilingual sentence-transformer model
- Run 4-way hybrid search: semantic + BM25 + graph + temporal (via Hindsight)
- Rerank results and generate a grounded answer via the LLM gateway
- Return structured results with source citations

Data flow:
  query → embed → hybrid_search(vector_db) → rerank → llm_generate → SearchResult

Hindsight hybrid-search modes (all four activated via budget="high"):
  1. Dense vector  — BGE-M3 embeddings, cosine similarity
  2. BM25 sparse   — keyword / exact-token matching
  3. Semantic reranking — MiniLM cross-encoder re-scores shortlist
  4. Graph spreading activation — entity/temporal link traversal for recall

Production env-switch:
  VECTOR_DB_PROVIDER=chromadb   -> HindsightRAGService (local Docker, Sprint 1)
  VECTOR_DB_PROVIDER=cloudflare -> Cloudflare Vectorize (prod, Sprint 2+)
"""

from __future__ import annotations

import hashlib
import logging
import re
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    answer: str
    sources: list[dict[str, str]]
    query_language: str
    result_languages: list[str]


class RAGService:
    """
    Orchestrates the full RAG pipeline for multilingual document search.
    Abstracts over local ChromaDB (dev) and Cloudflare Vectorize (prod).
    """

    def __init__(self) -> None:
        # TODO: Sprint 1 — initialize embedding model (sentence-transformers)
        # TODO: Sprint 1 — initialize vector DB client (ChromaDB or Vectorize)
        # TODO: Sprint 1 — initialize LLM client via Cloudflare AI Gateway
        pass

    async def search(self, query: str, language: str = "en") -> SearchResult:
        """
        Execute a multilingual RAG search.

        Args:
            query: Natural-language query in any supported EU language
            language: ISO 639-1 code of the query language

        Returns:
            SearchResult with grounded answer and source citations
        """
        # TODO: Sprint 1 — detect language if not specified
        # TODO: Sprint 1 — embed query with multilingual model
        # TODO: Sprint 1 — retrieve top-k documents from vector store
        # TODO: Sprint 1 — rerank with cross-encoder
        # TODO: Sprint 1 — generate answer via LLM with retrieved context
        raise NotImplementedError("Sprint 1 — RAG search pipeline")

    async def index_document(self, document_id: str, content: str, language: str) -> None:
        """
        Index a processed document into the vector store.

        Args:
            document_id: Unique identifier for the document
            content: Extracted text content (post-OCR)
            language: ISO 639-1 language code
        """
        # TODO: Sprint 1 — chunk document, embed chunks, upsert to vector store
        raise NotImplementedError("Sprint 1 — document indexing")

    async def stream_search(self, query: str, language: str = "en") -> object:
        """
        Streaming variant of search — yields SSE tokens as LLM generates.
        Used by the /search/stream SSE endpoint.
        """
        # TODO: Sprint 2 — implement SSE token streaming via LLM gateway
        raise NotImplementedError("Sprint 2 — streaming RAG search")


# ── Hindsight RAG Service (Sprint 1) ─────────────────────────────────────────

# Default chunk size in characters for document ingestion.
# Hindsight extracts facts per-chunk; ~800 chars keeps context tight.
_CHUNK_SIZE = 800
_CHUNK_OVERLAP = 100


def _chunk_text(text: str, size: int = _CHUNK_SIZE, overlap: int = _CHUNK_OVERLAP) -> list[str]:
    """
    Split *text* into overlapping character windows.

    A simple sliding-window chunker is sufficient for Sprint 1.
    BabelDOC-aware chunking (layout-preserving) will replace this in Sprint 2.
    """
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):  # pragma: no branch
        end = start + size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


class HindsightRAGService:
    """
    4-way hybrid RAG backed by a self-hosted Vectorize Hindsight instance.

    Retrieval modes (all activated with budget="high"):
      * Dense vector search       — BGE-M3 multilingual embeddings
      * BM25 sparse retrieval     — exact / keyword token matching
      * Semantic reranking        — MiniLM cross-encoder re-scores shortlist
      * Graph spreading activation — entity & temporal link traversal

    Env-switch:
      HINDSIGHT_API_URL    — base URL of the Hindsight API (default: http://localhost:8600)
      HINDSIGHT_BANK_ID    — bank (namespace) to read/write (default: evidence-eu-docs)
      HINDSIGHT_ACCESS_KEY — optional bearer token protecting the API

    Note: Cloudflare Vectorize is intentionally NOT wired here.
    The prod backend uses VECTOR_DB_PROVIDER=cloudflare to route to a separate service.
    """

    def __init__(
        self,
        base_url: str | None = None,
        bank_id: str | None = None,
        access_key: str | None = None,
        glossary_repo: object | None = None,
    ) -> None:
        # Lazy import so the rest of the app boots even if hindsight-client is absent.
        try:
            from hindsight_client import Hindsight
        except ImportError as exc:
            raise ImportError(
                "hindsight-client is required for HindsightRAGService. "
                "Run: pip install hindsight-client"
            ) from exc

        from app.core.config import settings  # local import avoids circular deps

        resolved_url = base_url or settings.HINDSIGHT_API_URL
        resolved_bank = bank_id or getattr(settings, "HINDSIGHT_BANK_ID", "evidence-eu-docs")
        resolved_key = access_key or getattr(settings, "HINDSIGHT_ACCESS_KEY", None) or None

        self._bank_id: str = str(resolved_bank)
        self._client: Any = Hindsight(
            base_url=resolved_url,
            api_key=resolved_key if resolved_key else None,
        )
        # GlossaryRepo for multilingual query expansion (ADR-005, ADR-010).
        # None = expansion disabled (graceful degradation).
        self._glossary_repo: object | None = glossary_repo
        logger.info(
            "HindsightRAGService initialised — url=%s bank=%s glossary=%s",
            resolved_url,
            resolved_bank,
            "enabled" if glossary_repo else "disabled",
        )

    # ── Public interface ──────────────────────────────────────────────────────

    async def ingest(
        self,
        doc_id: str,
        chunks: list[str],
        metadata: dict[str, Any],
    ) -> None:
        """
        Persist document chunks into Hindsight memory.

        Each element of *chunks* is stored as a separate Hindsight memory item
        under the same *doc_id* so they share entity/temporal links.
        Hindsight automatically deduplicates on re-ingest when document_id matches.

        Args:
            doc_id:   Unique document identifier (used for upsert deduplication).
            chunks:   Pre-split text chunks (use _chunk_text() or pass raw paragraphs).
            metadata: Arbitrary key-value pairs attached to every memory item
                      (e.g. {"language": "en", "source": "eu-treaty", "page": 1}).
        """
        if not chunks:
            logger.warning("ingest called with empty chunks for doc_id=%s — skipped", doc_id)
            return

        context: str = metadata.get("context", "")
        language: str = metadata.get("language", "en")
        tags: list[str] = [f"lang:{language}", *metadata.get("tags", [])]

        items = [
            {
                "content": chunk,
                "document_id": doc_id,
                "context": context,
                "metadata": metadata,
                "tags": tags,
            }
            for chunk in chunks
            if chunk.strip()
        ]

        if not items:
            logger.warning("ingest: all chunks were whitespace for doc_id=%s — skipped", doc_id)
            return

        logger.debug(
            "Ingesting %d chunks for doc_id=%s into bank=%s",
            len(items),
            doc_id,
            self._bank_id,
        )

        await self._client.aretain(
            bank_id=self._bank_id,
            items=items,
        )
        logger.info("Ingested %d chunks for doc_id=%s", len(items), doc_id)

    async def query(
        self,
        q: str,
        top_k: int = 5,
        lang: str = "en",
    ) -> list[dict[str, Any]]:
        """
        Run 4-way hybrid search and return the top-k memory results.

        Before dispatching to Hindsight, the query is expanded with canonical
        glossary terms in all three languages (ADR-005, ADR-010).  This injects
        cross-lingual synonyms into the search context so that, e.g., a German
        query for "Aufenthaltstitel" also retrieves documents mentioning
        "residence permit" or "titre de séjour".

        Hindsight activates all four retrieval modes automatically with budget="high":
          1. Dense vector search  (BGE-M3 embeddings)
          2. BM25 sparse search   (keyword token matching)
          3. Semantic reranking   (MiniLM cross-encoder)
          4. Graph spreading activation (entity + temporal links)

        Args:
            q:     Natural-language query in any supported EU language.
            top_k: Maximum number of results to return (default: 5).
            lang:  ISO 639-1 language of the query (default: en).
                   Used for glossary expansion tokenisation.

        Returns:
            List of dicts with keys: id, text, type, rank, chunk_id, entities.
            Empty list on no results — never raises on missing data.
        """
        # GDPR: never log raw query string — hash for correlation only (REM-6)
        q_hash = hashlib.sha256(q.encode()).hexdigest()[:8]
        logger.debug("Querying bank=%s q_hash=%s top_k=%d lang=%s", self._bank_id, q_hash, top_k, lang)

        # ── Glossary query expansion (graceful degradation) ──────────────────
        expanded_q = await self._expand_query_with_glossary(q, lang) if self._glossary_repo else q
        if expanded_q != q:
            logger.debug("Query expanded with glossary terms — q_hash=%s", q_hash)

        response = await self._client.arecall(
            bank_id=self._bank_id,
            query=expanded_q,
            budget="high",
            types=["world", "experience"],
            include_chunks=True,
            max_tokens=top_k * 512,
        )

        results: list[dict[str, Any]] = []
        raw_results = getattr(response, "results", []) or []

        for item in raw_results[:top_k]:
            results.append(
                {
                    "id": getattr(item, "id", None),
                    "text": getattr(item, "text", ""),
                    "type": getattr(item, "type", "world"),
                    "chunk_id": getattr(item, "chunk_id", None),
                    "entities": getattr(item, "entities", []),
                    "rank": len(results) + 1,
                }
            )

        logger.info(
            "query returned %d/%d results for q_hash=%s",
            len(results),
            len(raw_results),
            q_hash,
        )
        return results

    # ── Glossary Query Expansion ───────────────────────────────────────────────

    async def _expand_query_with_glossary(self, query: str, lang: str) -> str:
        """Expand *query* with canonical glossary terms across all three languages.

        Strategy (ADR-005 §4.3):
          1. Tokenise the query into lowercase word tokens (Unicode-aware).
          2. For each token >2 chars, fuzzy-match against the glossary_terms
             D1 table via GlossaryRepo.search_terms().
          3. Collect the canonical term_en, term_de, term_fr from each match.
          4. Append unique canonical terms to the query as additional context
             tokens so Hindsight's BM25 and dense retrieval can cross-match.

        Graceful degradation:
          - If the glossary repo is None or D1 is unreachable, returns the
            original query unmodified (logs a warning, never fails).
          - If no glossary matches are found, returns the original query.
          - Empty input → returned as-is.

        Pyodide-safe: uses only re + pure-Python str operations; no C extensions.
        """
        if not query or not query.strip():
            return query

        try:
            # Tokenise: extract alphabetic word tokens ≥3 chars
            tokens: set[str] = {
                t.lower()
                for t in re.findall(r"\b\w{3,}\b", query, re.UNICODE)
            }
            if not tokens:
                return query

            # Query glossary for each token — collect canonical triples
            canonical_terms: set[str] = set()
            for token in tokens:
                matches = await self._glossary_repo.search_terms(token, lang=lang)  # type: ignore[union-attr]
                for term in matches:
                    # Collect all three language variants
                    for attr in ("term_en", "term_de", "term_fr"):
                        val = getattr(term, attr, None)
                        if val and isinstance(val, str) and val.strip():
                            canonical_terms.add(val.strip().lower())

            if not canonical_terms:
                return query

            # Build expanded query: original + canonical terms as context
            # Use a delimiter that Hindsight's tokeniser won't confuse with natural language
            glossary_context = " ; ".join(sorted(canonical_terms))
            expanded = f"{query}  [glossary: {glossary_context}]"
            logger.debug(
                "Expanded query with %d glossary terms (lang=%s)",
                len(canonical_terms),
                lang,
            )
            return expanded

        except Exception as exc:
            # Never fail the RAG pipeline on glossary lookup failure.
            # D1 may be cold, network may be down, repo may be a stub.
            logger.warning(
                "Glossary expansion failed for lang=%s — passing original query (%s: %s)",
                lang,
                type(exc).__name__,
                exc,
            )
            return query

    # ── Convenience helper ────────────────────────────────────────────────────

    async def ingest_document(
        self,
        doc_id: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Chunk *content* automatically and ingest into Hindsight.

        High-level entry point for OCR / indexing pipelines.
        For pre-chunked data (e.g. BabelDOC paragraphs), call ingest() directly.
        """
        chunks = _chunk_text(content)
        await self.ingest(doc_id=doc_id, chunks=chunks, metadata=metadata or {})

    def close(self) -> None:
        """Release the underlying HTTP client."""
        if hasattr(self._client, "close"):
            self._client.close()
