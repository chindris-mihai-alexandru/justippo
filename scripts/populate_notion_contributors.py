"""Populate the Notion 'Actual Contributors' field from real GitHub evidence.

DRY by design:
  * contributor resolution reuses ``contribution_analytics`` ``import_github()`` —
    the *exact* issue→contributor graph the report already uses (same
    ``canonical_member`` / ``is_bot`` logic, same names), so values stay
    consistent with the dashboard.
  * all Notion writes go through ``notion_helpers.notion_request`` (shared with
    the GitHub→Notion sync workflow).

The field name ("Actual Contributors") is what ``sources/notion.py`` already
reads (``_CONTRIBUTOR_KEYS``). Populating it clears the "needs manual review"
flag for tasks that have a GitHub issue reference; tasks with no reference are
left for humans to fill.

Safe by default: dry-run prints the planned writes. Pass ``--apply`` to write.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # repo root
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tools" / "contribution-analytics"))

from notion_helpers import notion_request, notion_query_all  # noqa: E402
from contribution_analytics.config import Settings  # noqa: E402
from contribution_analytics.sources.github import import_github  # noqa: E402

DB_ID = os.environ.get("NOTION_DATABASE_ID", "38cbf1cf330681b484d0c68d7fc9505c")
PROPERTY_NAME = "Actual Contributors"


def ensure_property() -> None:
    """Add the 'Actual Contributors' rich_text property to the DB if missing."""
    _, db = notion_request("GET", f"/databases/{DB_ID}")
    existing = {k.lower(): k for k in db.get("properties", {})}
    if PROPERTY_NAME.lower() in existing:
        print(f"[schema] '{PROPERTY_NAME}' already present — skipping add.")
        return
    notion_request("PATCH", f"/databases/{DB_ID}", {"properties": {PROPERTY_NAME: {"rich_text": {}}}})
    print(f"[schema] added '{PROPERTY_NAME}' property to database.")


def github_contributor_map() -> dict[int, list[str]]:
    """Issue/PR number → list of evidence-backed contributor names (canonical)."""
    settings = Settings.from_env()
    items, _ = import_github(settings)
    out: dict[int, list[str]] = {}
    for it in items:
        ident = it.identifier
        key = ident[1:] if ident.startswith("#") else (ident[3:] if ident.startswith("PR#") else None)
        if key and key.isdigit():
            out[int(key)] = it.contributors()
    return out


def _issue_refs(page: dict) -> list[int]:
    gh = page.get("properties", {}).get("GitHub", {}).get("rich_text", [])
    txt = "".join(t.get("plain_text", "") for t in gh).replace(" ", "")
    return [int(n) for n in re.findall(r"#(\d+)", txt)]


def _field_text(page: dict) -> str:
    prop = page.get("properties", {}).get(PROPERTY_NAME, {})
    return "".join(t.get("plain_text", "") for t in prop.get("rich_text", [])).strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="perform the Notion writes (default: dry-run)")
    args = ap.parse_args()

    ensure_property()
    contrib = github_contributor_map()
    pages = notion_query_all()

    planned: list[tuple[str, list[str]]] = []
    already = 0
    no_ref = 0
    for page in pages:
        refs = _issue_refs(page)
        names: list[str] = []
        for n in refs:
            for name in contrib.get(n, []):
                if name not in names:
                    names.append(name)
        if not names:
            if _field_text(page):
                already += 1
            else:
                no_ref += 1
            continue
        planned.append((page["id"], names))

    verb = "APPLY" if args.apply else "DRY-RUN"
    print(f"\n[{verb}] {len(planned)} page(s) to write, {already} already set, {no_ref} need manual input")
    for page_id, names in planned:
        line = f"  {page_id}: {', '.join(names)}"
        if args.apply:
            notion_request("PATCH", f"/pages/{page_id}", {
                "properties": {PROPERTY_NAME: {"rich_text": [{"text": {"content": "; ".join(names)}}]}}
            })
            print(f"  [written] {line}")
        else:
            print(f"  [would write] {line}")

    if not args.apply:
        print("\nDry-run only. Re-run with --apply to perform the writes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
