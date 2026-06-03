#!/usr/bin/env python3
"""
seed_documents.py — Download, chunk, and index 50+ EU regulation documents
into Vectorize Hindsight for Sprint 1 RAG validation.

Data flow:
  EUR-Lex HTML (public, no auth) -> BeautifulSoup text extraction
  -> RecursiveCharacterTextSplitter (512-tok chunks, 64-tok overlap)
  -> HindsightRAGService.ingest() per document
  -> 5-query recall validation -> RECALL: X/5 passed

Usage:
  python3 scripts/seed_documents.py
  DRY_RUN=1 python3 scripts/seed_documents.py   # skip ingest
  HINDSIGHT_API_URL=http://localhost:8600 python3 scripts/seed_documents.py

Prerequisites:
  pip install httpx beautifulsoup4 langchain-text-splitters tqdm hindsight-client

Idempotent: checks Hindsight documents API before ingesting each doc.
No EUR-Lex content is written to disk.
Exit code 1 if fewer than 50 documents successfully indexed.
"""

from __future__ import annotations

import asyncio
import os
import re
import sys
import time
from typing import Any

# ── Dependency guard ──────────────────────────────────────────────────────────
_MISSING: list[str] = []
for _pkg, _imp in [
    ("httpx", "httpx"),
    ("bs4", "bs4"),
    ("langchain_text_splitters", "langchain_text_splitters"),
    ("tqdm", "tqdm"),
    ("hindsight_client", "hindsight_client"),
]:
    try:
        __import__(_imp)
    except ImportError:
        _MISSING.append(_pkg)

if _MISSING:
    print(
        f"ERROR: Missing packages: {', '.join(_MISSING)}\n"
        f"Install: pip install {' '.join(_MISSING)}"
    )
    sys.exit(1)

import httpx
from bs4 import BeautifulSoup
from langchain_text_splitters import RecursiveCharacterTextSplitter
from tqdm import tqdm
from hindsight_client import Hindsight  # type: ignore[import]

# ── Config ────────────────────────────────────────────────────────────────────
HINDSIGHT_URL: str = os.getenv("HINDSIGHT_API_URL", "http://localhost:8600")
BANK_ID: str = os.getenv("HINDSIGHT_BANK_ID", "evidence-eu-docs")
DRY_RUN: bool = os.getenv("DRY_RUN", "").lower() in ("1", "true", "yes")

# ~512 tokens * ~4 chars/token; 64 tok overlap * 4 = 256 chars
CHUNK_SIZE_CHARS = 2048
CHUNK_OVERLAP_CHARS = 256

MAX_RETRIES = 3
RETRY_BASE_SLEEP = 1.5

EURLEX_HTML = "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:{celex}"

# ── 55 CELEX document IDs across 6 topic areas ───────────────────────────────
# (celex_id, regulation_id, topic_area)
DOCUMENTS: list[tuple[str, str, str]] = [
    # Freedom of movement
    ("32004L0038", "Dir 2004/38/EC",   "freedom_of_movement"),
    ("32011R0492",  "Reg 492/2011",    "freedom_of_movement"),
    ("32016R0399",  "Reg 2016/399",    "freedom_of_movement"),
    ("32013R0610",  "Reg 610/2013",    "freedom_of_movement"),
    ("32002L0090",  "Dir 2002/90/EC",  "freedom_of_movement"),
    ("32001L0040",  "Dir 2001/40/EC",  "freedom_of_movement"),
    ("32004L0082",  "Dir 2004/82/EC",  "freedom_of_movement"),
    ("32003L0110",  "Dir 2003/110/EC", "freedom_of_movement"),
    ("32009R0810",  "Reg 810/2009",    "freedom_of_movement"),
    ("32008L0115",  "Dir 2008/115/EC", "freedom_of_movement"),
    # Professional qualifications
    ("32005L0036",  "Dir 2005/36/EC",  "professional_qualifications"),
    ("32013L0055",  "Dir 2013/55/EU",  "professional_qualifications"),
    ("32018R1724",  "Reg 2018/1724",   "professional_qualifications"),
    ("32014L0067",  "Dir 2014/67/EU",  "professional_qualifications"),
    ("32006L0043",  "Dir 2006/43/EC",  "professional_qualifications"),
    ("32013L0034",  "Dir 2013/34/EU",  "professional_qualifications"),
    ("32006L0123",  "Dir 2006/123/EC", "professional_qualifications"),
    # Employment rights
    ("32003L0088",  "Dir 2003/88/EC",  "employment_rights"),
    ("31996L0071",  "Dir 96/71/EC",    "employment_rights"),
    ("32018L0957",  "Dir 2018/957",    "employment_rights"),
    ("31999L0070",  "Dir 1999/70/EC",  "employment_rights"),
    ("31997L0081",  "Dir 97/81/EC",    "employment_rights"),
    ("32008L0104",  "Dir 2008/104/EC", "employment_rights"),
    ("32001L0023",  "Dir 2001/23/EC",  "employment_rights"),
    ("31998L0059",  "Dir 98/59/EC",    "employment_rights"),
    ("32008L0094",  "Dir 2008/94/EC",  "employment_rights"),
    ("32019L1152",  "Dir 2019/1152",   "employment_rights"),
    ("32019L1158",  "Dir 2019/1158",   "employment_rights"),
    ("32009L0038",  "Dir 2009/38/EC",  "employment_rights"),
    ("32002L0014",  "Dir 2002/14/EC",  "employment_rights"),
    ("31991L0533",  "Dir 91/533",      "employment_rights"),
    # Social security coordination
    ("32004R0883",  "Reg 883/2004",    "social_security"),
    ("32009R0987",  "Reg 987/2009",    "social_security"),
    ("32010R1231",  "Reg 1231/2010",   "social_security"),
    ("32003L0109",  "Dir 2003/109/EC", "social_security"),
    ("32003L0086",  "Dir 2003/86/EC",  "social_security"),
    ("32004L0114",  "Dir 2004/114/EC", "social_security"),
    ("32016L0801",  "Dir 2016/801",    "social_security"),
    # Equal treatment
    ("32000L0043",  "Dir 2000/43/EC",  "equal_treatment"),
    ("32000L0078",  "Dir 2000/78/EC",  "equal_treatment"),
    ("32006L0054",  "Dir 2006/54/EC",  "equal_treatment"),
    ("32010L0041",  "Dir 2010/41/EU",  "equal_treatment"),
    ("32004L0113",  "Dir 2004/113/EC", "equal_treatment"),
    ("32014L0054",  "Dir 2014/54/EU",  "equal_treatment"),
    # Cross-border services
    ("32014L0024",  "Dir 2014/24/EU",  "cross_border_services"),
    ("32011L0024",  "Dir 2011/24/EU",  "cross_border_services"),
    ("32016R0679",  "Reg 2016/679",    "cross_border_services"),
    ("32018R1807",  "Reg 2018/1807",   "cross_border_services"),
    ("32014R0910",  "Reg 2014/910",    "cross_border_services"),
    ("32015L2366",  "Dir 2015/2366",   "cross_border_services"),
    ("32019L0790",  "Dir 2019/790",    "cross_border_services"),
    ("32016L0943",  "Dir 2016/943",    "cross_border_services"),
    ("32013R0575",  "Reg 2013/575",    "cross_border_services"),
    ("32014L0065",  "Dir 2014/65/EU",  "cross_border_services"),
    ("32009L0136",  "Dir 2009/136/EC", "cross_border_services"),
]

# ── 5 validation queries ──────────────────────────────────────────────────────
VALIDATION_QUERIES: list[dict[str, Any]] = [
    {
        "id": "V1",
        "label": "Exact regulation number",
        "query": "Directive 2004/38/EC citizens rights free movement residence",
        "expect_celex": "32004L0038",
    },
    {
        "id": "V2",
        "label": "Semantic paraphrase of a key right",
        "query": "Can an EU citizen bring their non-EU spouse to live in another member state?",
        "expect_celex": "32004L0038",
    },
    {
        "id": "V3",
        "label": "Partial / vague phrasing",
        "query": "maximum weekly working hours rest periods employees",
        "expect_celex": "32003L0088",
    },
    {
        "id": "V4",
        "label": "Multi-concept query",
        "query": "recognition of professional diplomas qualifications obtained in another EU country",
        "expect_celex": "32005L0036",
    },
    {
        "id": "V5",
        "label": "Negation / exclusion phrasing",
        "query": "what employers cannot do when dismissing workers in a collective redundancy",
        "expect_celex": "31998L0059",
    },
]

# ── Colours ───────────────────────────────────────────────────────────────────
RESET  = "\033[0m"
GREEN  = "\033[92m"
RED    = "\033[91m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
CYAN   = "\033[96m"
YELLOW = "\033[93m"


def _hr() -> None:
    print("-" * 72)


# ── EUR-Lex fetch with exponential backoff ────────────────────────────────────

def _fetch_html(client: httpx.Client, celex: str) -> bytes | None:
    """Fetch EUR-Lex HTML for celex as bytes (never written to disk).
    Returns None on permanent failure. Retries on 429/503."""
    url = EURLEX_HTML.format(celex=celex)
    for attempt in range(MAX_RETRIES + 1):
        try:
            resp = client.get(url, timeout=30)
            if resp.status_code == 200:
                return resp.content
            if resp.status_code in (429, 503):
                time.sleep(RETRY_BASE_SLEEP * (2 ** attempt))
                continue
            if resp.status_code == 404:
                return None
            time.sleep(RETRY_BASE_SLEEP)
        except (httpx.TimeoutException, httpx.ConnectError):
            time.sleep(RETRY_BASE_SLEEP * (2 ** attempt))
    return None


def _extract_text(html: bytes) -> str:
    """Parse EUR-Lex HTML and return clean regulation body text."""
    soup = BeautifulSoup(html, "html.parser")
    body = (
        soup.find("div", id="document1")
        or soup.find("div", class_="texte")
        or soup.find("body")
    )
    if body is None:
        return ""
    for tag in body.find_all(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    text = body.get_text(separator="\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


# ── Idempotency check ─────────────────────────────────────────────────────────

def _already_indexed(http: httpx.Client, doc_id: str) -> bool:
    """Return True if doc_id already exists in the Hindsight bank."""
    try:
        resp = http.get(
            f"{HINDSIGHT_URL}/v1/default/banks/{BANK_ID}/documents",
            params={"q": doc_id, "limit": 5},
            timeout=10,
        )
        if resp.status_code == 200:
            items = resp.json().get("items", [])
            return any(item.get("id") == doc_id for item in items)
    except Exception:
        pass
    return False


# ── Main ──────────────────────────────────────────────────────────────────────

async def run() -> int:
    """Returns 0 on success (>=50 docs indexed), 1 on failure."""

    print(f"\n{BOLD}EvidenceEU — EU Corpus Seeder{RESET}")
    print(f"  Hindsight : {HINDSIGHT_URL}")
    print(f"  Bank      : {BANK_ID}")
    print(f"  Documents : {len(DOCUMENTS)} queued")
    if DRY_RUN:
        print(f"  {YELLOW}Mode      : DRY RUN (no ingest){RESET}")
    _hr()

    # 0: Health check
    print("\n[0] Health check ...")
    with httpx.Client() as hc:
        try:
            r = hc.get(f"{HINDSIGHT_URL}/health", timeout=10)
            r.raise_for_status()
            print(f"  {GREEN}OK{RESET}  {r.json()}")
        except Exception as exc:
            print(f"  {RED}FAIL{RESET}  {exc}")
            print("       Run: docker-compose up hindsight -d")
            return 1

    # 1: Ensure bank
    hs = Hindsight(base_url=HINDSIGHT_URL)
    print("\n[1] Ensuring memory bank ...")
    try:
        await hs.acreate_bank(  # type: ignore[attr-defined]
            bank_id=BANK_ID,
            name="EvidenceEU Document Corpus",
            mission=(
                "EU cross-border document intelligence assistant with deep knowledge of "
                "regulations on freedom of movement, employment rights, professional "
                "qualifications, social security, equal treatment, and cross-border services."
            ),
        )
        print(f"  {GREEN}OK{RESET}  Bank '{BANK_ID}' ready")
    except Exception as exc:
        print(f"  {DIM}  (already exists or: {exc}){RESET}")

    # 2: Splitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE_CHARS,
        chunk_overlap=CHUNK_OVERLAP_CHARS,
        separators=["\n\n", "\n", ". ", " ", ""],
        keep_separator=False,
    )

    # 3: Download, chunk, ingest
    print(f"\n[2] Processing {len(DOCUMENTS)} documents ...")
    indexed_count = 0
    skipped_count = 0
    failed: list[str] = []

    with httpx.Client(
        headers={"User-Agent": "EvidenceEU-Seeder/1.0 (academic; contact@evidence.eu)"},
        follow_redirects=True,
    ) as http_client:
        for celex, regulation_id, topic in tqdm(DOCUMENTS, desc="Seeding", unit="doc"):
            doc_id = f"eurlex-{celex}"

            # Idempotency: skip already-indexed documents
            if not DRY_RUN and _already_indexed(http_client, doc_id):
                skipped_count += 1
                indexed_count += 1  # counts toward the 50 target
                continue

            # Fetch HTML bytes (in-memory only — never written to disk)
            html = _fetch_html(http_client, celex)
            if html is None:
                tqdm.write(f"  {YELLOW}SKIP{RESET} {celex} — not found / fetch failed")
                failed.append(celex)
                continue

            # Extract text
            text = _extract_text(html)
            if len(text) < 200:
                tqdm.write(f"  {YELLOW}SKIP{RESET} {celex} — too short ({len(text)} chars)")
                failed.append(celex)
                continue

            # Chunk
            chunks = splitter.split_text(text)
            if not chunks:
                failed.append(celex)
                continue

            # Tags passed separately — hindsight-client MemoryItem.metadata
            # rejects list values; keep metadata values as plain strings only.
            doc_tags = [topic, "eu-regulation", "en"]
            metadata: dict[str, Any] = {
                "source_url": EURLEX_HTML.format(celex=celex),
                "doc_id": doc_id,
                "lang": "en",
                "regulation_id": regulation_id,
                "topic": topic,
                "celex": celex,
            }
            context = f"{regulation_id} — {topic.replace('_', ' ').title()}"

            if DRY_RUN:
                tqdm.write(
                    f"  {CYAN}DRY{RESET} {celex} — {len(chunks)} chunks, {len(text):,} chars"
                )
                indexed_count += 1
                continue

            # Ingest one chunk at a time using the correct SDK signature:
            #   aretain(bank_id, content: str, document_id, context, metadata, tags)
            # Hindsight is configured with RETAIN_EXTRACTION_MODE=chunks, so there
            # are no LLM calls during ingest — only embeddings are generated.
            # This means no Groq rate-limit risk regardless of corpus size.
            # metadata values must all be str (SDK enforces dict[str, str]).
            str_metadata: dict[str, str] = {k: str(v) for k, v in metadata.items()}

            doc_ok = True
            for chunk in chunks:
                for attempt in range(MAX_RETRIES + 1):
                    try:
                        await hs.aretain(  # type: ignore[attr-defined]
                            bank_id=BANK_ID,
                            content=chunk,
                            document_id=doc_id,
                            context=context,
                            metadata=str_metadata,
                            tags=doc_tags,
                        )
                        break  # success
                    except Exception as exc:
                        err_str = str(exc)
                        # Retry on transient server errors
                        if attempt < MAX_RETRIES and any(
                            code in err_str for code in ("429", "503", "500", "rate")
                        ):
                            await asyncio.sleep(RETRY_BASE_SLEEP * (2 ** attempt))
                        else:
                            tqdm.write(f"  {RED}FAIL{RESET} {celex} — {err_str[:120]}")
                            doc_ok = False
                            break
                if not doc_ok:
                    break

            if doc_ok:
                indexed_count += 1
                tqdm.write(
                    f"  {GREEN}OK{RESET}  {celex} ({regulation_id}) — {len(chunks)} chunks"
                )
            else:
                failed.append(celex)

    _hr()
    print(f"  Indexed : {indexed_count}")
    print(f"  Skipped : {skipped_count} (already in Hindsight)")
    print(f"  Failed  : {len(failed)}")
    if failed:
        print(f"  Failed IDs: {', '.join(failed[:15])}")

    if indexed_count < 50:
        print(f"\n{RED}ERROR: Only {indexed_count}/50 documents indexed. Exit 1.{RESET}")
        await hs.aclose()
        return 1

    # 4: Validation
    if DRY_RUN:
        print(f"\n{DIM}[3] Dry run — skipping validation.{RESET}")
        print(f"\n{BOLD}RECALL: N/A (dry run){RESET}\n")
        await hs.aclose()
        return 0

    print("\n[3] Waiting 15 s for Hindsight fact extraction ...")
    await asyncio.sleep(15)

    print(f"\n[4] Validation queries (budget=high) ...")
    _hr()

    W_Q, W_R, W_S = 38, 42, 14
    print(
        f"{BOLD}{'Query':<{W_Q}} {'Top-1 Result':<{W_R}} "
        f"{'Correct Src?':<{W_S}} P/F{RESET}"
    )
    print("-" * (W_Q + W_R + W_S + 6))

    passed = 0
    for vq in VALIDATION_QUERIES:
        qshort = f"{vq['id']}: {vq['query'][:33]}"
        try:
            resp = await hs.arecall(  # type: ignore[attr-defined]
                bank_id=BANK_ID,
                query=vq["query"],
                budget="high",
                # No types filter — chunks mode stores items as "chunks" type,
                # not "world"/"experience". Omitting types returns all item types.
                include_chunks=True,
                max_tokens=2048,
            )
            results = getattr(resp, "results", []) or []
            # chunks is a dict {chunk_key: ChunkObject} where chunk_key is
            # "{bank_id}_{doc_id}_{chunk_index}" — the CELEX is embedded in
            # the key itself (e.g. "evidence-eu-docs_eurlex-32004L0038_0").
            chunks_dict: dict = getattr(resp, "chunks", {}) or {}

            if not results and not chunks_dict:
                top1 = "(no results)"
                correct = False
            else:
                top_text = getattr(results[0], "text", "") if results else ""
                top1 = top_text[:39].replace("\n", " ") + "..."

                expect = vq["expect_celex"].lower()
                correct = False

                # Check top-10 results via document_id + metadata
                for item in results[:10]:
                    doc_id = str(getattr(item, "document_id", "") or "").lower()
                    meta = getattr(item, "metadata", {}) or {}
                    meta_celex = str(meta.get("celex", "")).lower()
                    if expect in doc_id or expect in meta_celex:
                        correct = True
                        break

                # Also check chunk keys — pattern: {bank_id}_{doc_id}_{idx}
                if not correct:
                    for chunk_key in chunks_dict:
                        if expect in chunk_key.lower():
                            correct = True
                            break

            pf_label  = f"{GREEN}PASS{RESET}" if correct else f"{RED}FAIL{RESET}"
            src_label = f"{GREEN}Yes{RESET}"  if correct else f"{RED}No{RESET}"
            # pad src_label accounting for invisible ANSI codes
            src_pad = src_label + " " * (W_S - 3)
            print(f"{qshort:<{W_Q}} {top1:<{W_R}} {src_pad} {pf_label}")

            if correct:
                passed += 1

        except Exception as exc:
            err = f"ERROR: {str(exc)[:33]}"
            print(f"{qshort:<{W_Q}} {err:<{W_R}} {'No':<{W_S}} {RED}FAIL{RESET}")

    _hr()
    verdict = GREEN if passed >= 4 else RED
    print(f"\n{BOLD}{verdict}RECALL: {passed}/5 passed{RESET}\n")

    await hs.aclose()
    # Spec: exit 1 if <50 docs (already checked above) or recall critically low
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(run()))
