#!/usr/bin/env python3
"""
test_hindsight.py — Sprint 1 smoke test for the self-hosted Hindsight RAG service.

What this does:
  1. Ingests a sample English paragraph about EU freedom of movement.
  2. Runs 5 test queries across retrieval difficulty levels.
  3. Prints recall results and a PASS/FAIL verdict per query.

Usage:
  # From repo root, with docker-compose stack running:
  python scripts/test_hindsight.py

  # Or point at a custom Hindsight URL:
  HINDSIGHT_API_URL=http://localhost:8600 python scripts/test_hindsight.py

Prerequisites:
  pip install hindsight-client httpx
  docker-compose up hindsight   # wait ~30 s for first startup
"""

from __future__ import annotations

import asyncio
import os
import sys
import textwrap
from typing import Any

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
HINDSIGHT_URL: str = os.getenv("HINDSIGHT_API_URL", "http://localhost:8600")
BANK_ID: str = "test-eu-freedom"
DOC_ID: str = "eu-freedom-of-movement-sample"

# ---------------------------------------------------------------------------
# Sample corpus — one paragraph about EU freedom of movement
# ---------------------------------------------------------------------------
SAMPLE_TEXT = textwrap.dedent("""
    Under Article 21 of the Treaty on the Functioning of the European Union (TFEU),
    every citizen of the Union has the right to move and reside freely within the
    territory of the Member States, subject to the limitations and conditions laid
    down in the Treaties and the measures adopted to give them effect.

    Directive 2004/38/EC, also known as the Citizens' Rights Directive, codifies and
    simplifies the rules governing the free movement of EU citizens and their family
    members across Member States. Citizens who reside in another EU country for more
    than three months must register with the local authorities. After five years of
    continuous legal residence, they acquire the right of permanent residence.

    Family members of EU citizens — including non-EU nationals — are entitled to
    accompany or join the citizen in the host Member State. The host state may impose
    administrative formalities such as registration cards, but may not condition the
    right of residence on compliance with formalities that were never required.

    Germany requires EU citizens to register their address with the local Einwohnermeldeamt
    within two weeks of moving in. France, by contrast, does not impose a registration
    obligation on EU citizens staying for fewer than three months.
""").strip()

# ---------------------------------------------------------------------------
# Test queries — 5 retrieval difficulty levels
# ---------------------------------------------------------------------------
TEST_QUERIES: list[dict[str, Any]] = [
    {
        "id": "Q1",
        "label": "Exact keyword",
        "query": "Article 21 TFEU free movement",
        "expect_non_empty": True,
    },
    {
        "id": "Q2",
        "label": "Semantic paraphrase",
        "query": "Can EU nationals live in any member country they choose?",
        "expect_non_empty": True,
    },
    {
        "id": "Q3",
        "label": "Vague / partial",
        "query": "registration rules Europe",
        "expect_non_empty": True,
    },
    {
        "id": "Q4",
        "label": "Multi-concept",
        "query": "What are the rights of non-EU family members moving with an EU citizen to Germany?",
        "expect_non_empty": True,
    },
    {
        "id": "Q5",
        "label": "Negation-style",
        "query": "What formalities can a host state NOT impose on EU citizens?",
        "expect_non_empty": True,
    },
]

# ---------------------------------------------------------------------------
# Terminal helpers
# ---------------------------------------------------------------------------
RESET = "\033[0m"
GREEN = "\033[92m"
RED   = "\033[91m"
BOLD  = "\033[1m"
DIM   = "\033[2m"


def _pass(msg: str) -> None:
    print(f"  {GREEN}PASS{RESET}  {msg}")


def _fail(msg: str) -> None:
    print(f"  {RED}FAIL{RESET}  {msg}")


def _hr() -> None:
    print("-" * 70)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
async def run() -> int:
    """Returns exit code: 0 = all pass, 1 = at least one failure."""
    try:
        from hindsight_client import Hindsight  # type: ignore[import]
    except ImportError:
        print("ERROR: hindsight-client not installed.\nRun: pip install hindsight-client")
        return 1

    print(f"\n{BOLD}EvidenceEU — Hindsight Sprint 1 Smoke Test{RESET}")
    print(f"  URL  : {HINDSIGHT_URL}")
    print(f"  Bank : {BANK_ID}")
    _hr()

    client = Hindsight(base_url=HINDSIGHT_URL)

    # Step 0: health check
    print("\n[0] Health check ...")
    try:
        import httpx
        r = httpx.get(f"{HINDSIGHT_URL}/health", timeout=10)
        r.raise_for_status()
        print(f"  {GREEN}OK{RESET}  Hindsight is up (HTTP {r.status_code})")
    except Exception as exc:
        print(f"  {RED}FAIL{RESET}  Cannot reach {HINDSIGHT_URL} — {exc}")
        print("       Is the hindsight container running?  docker-compose up hindsight")
        return 1

    # Step 1: ensure bank exists
    print("\n[1] Ensuring memory bank exists ...")
    try:
        client.create_bank(  # type: ignore[attr-defined]
            bank_id=BANK_ID,
            name="EvidenceEU Test Bank",
            mission=(
                "I am an EU cross-border document assistant. "
                "I recall legal rights, procedures, and country-specific rules "
                "about freedom of movement, document recognition, and residency."
            ),
        )
        print(f"  {GREEN}OK{RESET}  Bank '{BANK_ID}' ready")
    except Exception as exc:
        # Bank already exists — that's fine
        print(f"  {DIM}  (bank already exists or: {exc}){RESET}")

    # Step 2: ingest sample document
    print(f"\n[2] Ingesting sample document ({len(SAMPLE_TEXT)} chars) ...")
    try:
        await client.aretain(  # type: ignore[attr-defined]
            bank_id=BANK_ID,
            content=SAMPLE_TEXT,
            document_id=DOC_ID,
            context="EU freedom of movement legal corpus",
            metadata={"language": "en", "source": "EU Treaty / Directive 2004/38/EC"},
        )
        print(f"  {GREEN}OK{RESET}  Document queued for fact extraction")
    except Exception as exc:
        print(f"  {RED}FAIL{RESET}  Ingest failed: {exc}")
        client.close()
        return 1

    # Brief pause — Hindsight processes facts in a background worker
    print(f"  {DIM}Waiting 8 s for async fact extraction ...{RESET}")
    await asyncio.sleep(8)

    # Step 3: run queries
    print(f"\n[3] Running {len(TEST_QUERIES)} test queries (budget=high) ...")
    _hr()

    failures = 0
    for tq in TEST_QUERIES:
        print(f"\n  {BOLD}{tq['id']} — {tq['label']}{RESET}")
        print(f"  Query : {tq['query']!r}")
        try:
            response = await client.arecall(  # type: ignore[attr-defined]
                bank_id=BANK_ID,
                query=tq["query"],
                budget="high",
                types=["world", "experience"],
                include_chunks=True,
                max_tokens=2048,
            )
            results = getattr(response, "results", []) or []
            print(f"  Hits  : {len(results)}")
            for i, r in enumerate(results[:3], 1):
                snippet = getattr(r, "text", "")[:110].replace("\n", " ")
                print(f"    [{i}] {snippet}{DIM}...{RESET}")

            if tq["expect_non_empty"] and len(results) == 0:
                _fail("Expected results but got none")
                failures += 1
            else:
                _pass(f"Got {len(results)} result(s)")
        except Exception as exc:
            _fail(f"Query raised exception: {exc}")
            failures += 1

    # Summary
    _hr()
    total = len(TEST_QUERIES)
    passed = total - failures
    print(f"\n{BOLD}Results: {passed}/{total} passed{RESET}")
    if failures == 0:
        print(f"{GREEN}All tests passed{RESET}\n")
    else:
        print(f"{RED}{failures} test(s) failed{RESET}\n")

    client.close()
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(run()))
