"""
Glossary Repository — D1 / SQLite data access for glossary_terms.

This module provides the data-access contract that the RAG engine and
translation service depend on.  Karen owns the full D1 async implementation;
the stubs below return safe defaults so the integration points are wired
and the system degrades gracefully when D1 is unavailable.

Architecture:
    GlossaryRepo
      ├── upsert_terms()   → INSERT OR REPLACE via D1Client.execute()
      ├── search_terms()   → fuzzy search via D1Client (LIKE / prefix)
      └── get_all_terms()  → SELECT * with optional lang filter

All methods are async and must work in both environments:
    Docker (uvicorn)  → aiosqlite (SQLite file)
    Cloudflare Workers → D1 binding (Pyodide)

Pyodide constraints:
    - No threading, no create_engine, no SQLAlchemy sessions
    - All DB access goes through D1Client (app.db.d1_client)
    - D1Client primitives: .execute() (writes), .fetch_one() (single row),
      .fetch_all() (multi-row SELECT — required for search_terms / get_all_terms)
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class GlossaryRepo:
    """Data-access layer for glossary_terms (D1 / SQLite).

    Karen: replace each stub below with real D1Client calls.
    See D1Client in app.db.d1_client for available primitives:
      .execute(sql, params)    → bool        (INSERT/UPDATE/DELETE)
      .fetch_one(sql, params)  → dict|None   (SELECT single row)
      .fetch_all(sql, params)  → list[dict]  (SELECT multiple rows)
    All primitives degrade gracefully — they log + return False/None/[] on error, never raise.
    """

    # TODO(Karen): accept D1Client | aiosqlite connection in __init__
    def __init__(self, db: object | None = None) -> None:
        """*db* will be a D1Client (Workers) or aiosqlite connection (Docker).

        For now, None is accepted so the RAG expansion wiring works
        without any DB at all (returns empty results → passes original query).
        """
        self._db = db

    # ── Write ──────────────────────────────────────────────────────────────

    # TODO(Karen): implement full D1 logic
    async def upsert_terms(
        self,
        terms: list[dict[str, object]],
        doc_id: str,
        lang: str,
    ) -> list:  # type: ignore[type-arg]  # returns list[GlossaryTermRecord]
        """Insert or replace glossary terms extracted from a document.

        Uses INSERT OR REPLACE (D1 SQLite) with the UNIQUE(term_en, term_de,
        term_fr) constraint to deduplicate.  Fire-and-forget — errors are
        logged but never raised (don't fail document extraction on D1 write).

        Args:
            terms:  List of dicts with keys: term_en, term_de, term_fr,
                    definition, confidence.
            doc_id: Source document UUID.
            lang:   ISO 639-1 language of the source document.

        Returns:
            List of GlossaryTermRecord that were inserted/updated.
        """
        logger.info("upsert_terms stub — %d terms for doc=%s (lang=%s)", len(terms), doc_id, lang)
        return []

    # ── Read ───────────────────────────────────────────────────────────────

    # TODO(Karen): implement full D1 logic
    async def search_terms(
        self,
        query: str,
        lang: str | None = None,
    ) -> list:  # type: ignore[type-arg]  # returns list[GlossaryTermRecord]
        """Fuzzy-search glossary terms.

        Args:
            query:  Search string (a word or short phrase in any language).
            lang:   Optional ISO 639-1 filter (e.g., only match against
                    term_de column).  None = search all three columns.

        Returns:
            Matching GlossaryTermRecord list, or empty list if no matches
            or DB unavailable.
        """
        logger.debug("search_terms stub — query=%r lang=%s", query, lang)
        return []

    # TODO(Karen): implement full D1 logic
    async def get_all_terms(
        self,
        lang: str | None = None,
    ) -> list:  # type: ignore[type-arg]  # returns list[GlossaryTermRecord]
        """Return all glossary terms, optionally filtered by source language.

        Args:
            lang: ISO 639-1 filter on source_lang column. None = all languages.

        Returns:
            List of GlossaryTermRecord, or empty list if DB unavailable.
        """
        logger.debug("get_all_terms stub — lang=%s", lang)
        return []
