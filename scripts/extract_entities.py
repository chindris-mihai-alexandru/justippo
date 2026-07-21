#!/usr/bin/env python3

from __future__ import annotations

import hashlib
import os
import sys
import time
from typing import Any

import httpx

_IS_TTY: bool = sys.stdout.isatty()

if _IS_TTY:
    RESET = "\033[0m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    CYAN = "\033[96m"
    YELLOW = "\033[93m"
else:
    RESET = GREEN = RED = BOLD = DIM = CYAN = YELLOW = ""


def _hr() -> None:
    print("-" * 72)


D1_API_URL: str = os.getenv("D1_API_URL", "http://localhost:8787")
DRY_RUN: bool = os.getenv("DRY_RUN", "").lower() in ("1", "true", "yes")

LEGAL_ENTITY_PATTERNS: list[tuple[str, str]] = [
    (r"\b(Commission\s+(Implementing\s+)?Regulation\s+\(?EU\)?\s+No\s+\d+/\d{4})\b", "LAW"),
    (r"\b(Directive\s+\d{4}/\d{2}/EC)\b", "LAW"),
    (r"\b(Regulation\s+\(?EC\)?\s+No\s+\d+/\d{4})\b", "LAW"),
    (r"\b(Regulation\s+\(?EU\)?\s+\d{4}/\d{1,4})\b", "LAW"),
    (r"\b(Decision\s+No\s+\d+/\d{4})\b", "LAW"),
    (r"\b((?:Treaty\s+on\s+the\s+Functioning\s+of\s+the\s+European\s+Union|TFEU))\b", "LAW"),
]


def _load_spacy_pipeline(lang: str) -> Any:
    import spacy

    models = {
        "en": "en_core_web_lg",
        "de": "de_core_news_lg",
        "fr": "fr_core_news_lg",
    }
    model_name = models.get(lang, "en_core_web_lg")
    return spacy.load(model_name)


def extract_entities_from_text(nlp: Any, text: str, lang: str) -> list[dict[str, Any]]:
    import re

    doc = nlp(text[:50000])
    entities: dict[str, dict[str, Any]] = {}

    for ent in doc.ents:
        if ent.label_ in ("PERSON", "ORG", "GPE", "LAW", "DATE", "LOC"):
            name = ent.text.strip()
            if len(name) < 3:
                continue
            key = f"{name}:{ent.label_}"
            if key in entities:
                entities[key]["mentions"] += 1
            else:
                entities[key] = {
                    "name": name,
                    "type": ent.label_,
                    "language": lang,
                    "mentions": 1,
                }

    for pattern, label in LEGAL_ENTITY_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            name = match.group(1).strip()
            key = f"{name}:{label}"
            if key in entities:
                entities[key]["mentions"] += 1
            else:
                entities[key] = {
                    "name": name,
                    "type": label,
                    "language": lang,
                    "mentions": 1,
                }

    return list(entities.values())


def entity_id(name: str, entity_type: str) -> str:
    raw = f"{name}:{entity_type}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def fetch_documents(http: httpx.Client) -> list[dict[str, Any]]:
    resp = http.get(f"{D1_API_URL}/api/v1/documents/", timeout=30)
    resp.raise_for_status()
    return resp.json().get("documents", resp.json())


def write_entities_to_d1(
    http: httpx.Client,
    doc_id: str,
    entities: list[dict[str, Any]],
) -> None:
    if DRY_RUN:
        return

    for ent in entities:
        eid = entity_id(ent["name"], ent["type"])
        try:
            http.post(
                f"{D1_API_URL}/api/v1/query",
                json={
                    "sql": (
                        "INSERT OR IGNORE INTO entities "
                        "(id, name, entity_type, language) "
                        "VALUES (?, ?, ?, ?)"
                    ),
                    "params": [eid, ent["name"], ent["type"], ent["language"]],
                },
                timeout=10,
            )
            http.post(
                f"{D1_API_URL}/api/v1/query",
                json={
                    "sql": (
                        "INSERT OR REPLACE INTO document_entities "
                        "(doc_id, entity_id, mentions) "
                        "VALUES (?, ?, ?)"
                    ),
                    "params": [doc_id, eid, ent["mentions"]],
                },
                timeout=10,
            )
        except Exception as exc:
            print(f"  {YELLOW}WARN{RESET} D1 write failed ({eid}): {exc}")


def run() -> int:
    print(f"\n{BOLD}EvidenceEU — NER Entity Extraction{RESET}")
    print("  Pipeline: en_core_web_lg + de_core_news_lg + fr_core_news_lg")
    print("  Patterns: PERSON, ORG, GPE, LAW, DATE, LOC + regex legal citations")
    if DRY_RUN:
        print(f"  {YELLOW}Mode    : DRY RUN (no D1 writes){RESET}")
    print()
    _hr()

    nlp_en = _load_spacy_pipeline("en")
    nlp_de = _load_spacy_pipeline("de")
    nlp_fr = _load_spacy_pipeline("fr")
    nlp_map = {"en": nlp_en, "de": nlp_de, "fr": nlp_fr}

    with httpx.Client(timeout=60) as http:
        docs = fetch_documents(http)
        print(f"  Fetched {len(docs)} documents\n")

        total_entities = 0
        t0 = time.monotonic()

        for doc in docs:
            doc_id = doc.get("doc_id") or doc.get("id", "")
            text = doc.get("text") or doc.get("content", "")
            lang = doc.get("language") or doc.get("lang", "en")
            if not text or not doc_id:
                continue

            nlp = nlp_map.get(lang, nlp_en)
            entities = extract_entities_from_text(nlp, text, lang)

            if entities:
                write_entities_to_d1(http, doc_id, entities)
                total_entities += len(entities)
                if (len(entities)) > 0:
                    print(f"  {GREEN}{len(entities):>3}{RESET} entities  {doc_id}")

        elapsed = time.monotonic() - t0

    _hr()
    print(f"  Entities extracted: {total_entities}")
    print(f"  Elapsed: {elapsed:.1f}s")
    print(f"\n{GREEN}Done{RESET}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
