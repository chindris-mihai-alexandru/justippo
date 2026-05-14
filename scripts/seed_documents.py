"""
Seed Script — EU Public Document Indexing (Sprint 1)

Responsibilities:
- Download a curated set of EU public documents (EUR-Lex, national registers)
- Extract text content via OCRService
- Index into the vector store via RAGService
- Support incremental updates (skip already-indexed documents)

Usage:
    docker compose exec backend python scripts/seed_documents.py
    # or with filter:
    docker compose exec backend python scripts/seed_documents.py --language de --limit 10

Sprint 1: Index 50 documents across EN/DE/FR to validate the RAG pipeline.
"""

import asyncio
import argparse
from pathlib import Path

# TODO: Sprint 1 — import RAGService, OCRService
# from app.services.rag_service import RAGService
# from app.services.ocr_service import OCRService

# Curated seed corpus — EU public documents freely available
SEED_DOCUMENTS = [
    {
        "title": "GDPR Full Text (EN)",
        "url": "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32016R0679",
        "language": "en",
        "type": "regulation",
    },
    {
        "title": "EU AI Act (EN)",
        "url": "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32024R1689",
        "language": "en",
        "type": "regulation",
    },
    {
        "title": "Single Digital Gateway Regulation (DE)",
        "url": "https://eur-lex.europa.eu/legal-content/DE/TXT/PDF/?uri=CELEX:32018R1724",
        "language": "de",
        "type": "regulation",
    },
    # TODO: Sprint 1 — expand to 50+ documents across EN/DE/FR
    # Focus: residency forms, tax declarations, social-security documents, EU regulations
]


async def seed(language: str | None = None, limit: int | None = None) -> None:
    """Download and index seed documents into the vector store."""
    # TODO: Sprint 1 — implement download, OCR extraction, and indexing
    documents = SEED_DOCUMENTS
    if language:
        documents = [d for d in documents if d["language"] == language]
    if limit:
        documents = documents[:limit]

    print(f"Seeding {len(documents)} documents...")
    for doc in documents:
        print(f"  → {doc['title']} ({doc['language']}) — NOT IMPLEMENTED (Sprint 1)")
    print("Seed complete (skeleton run — no actual indexing yet)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed EU public documents into vector store")
    parser.add_argument("--language", help="Filter by language (en/de/fr)", default=None)
    parser.add_argument("--limit", type=int, help="Max documents to seed", default=None)
    args = parser.parse_args()
    asyncio.run(seed(language=args.language, limit=args.limit))
