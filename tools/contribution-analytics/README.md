# EvidenceEU — Contribution Analytics Mini-App

A small, **dependency-free** web app that produces a *fair, evidence-based*
project-participation report for the EvidenceEU capstone team. It measures
contribution across **GitHub Issues, Pull Requests, PR reviews & comments,
Notion sprint tasks**, and (optionally) **legacy ClickUp CSV exports**.

> **Assignment is not contribution.** GitHub issues and Notion tasks were
> distributed evenly during planning, but the actual work was often done by
> different people. This tool therefore treats the assignee as *metadata only*
> and scores participation from **evidence of actual work** — PR authorship,
> reviews, substantial discussion, design/documentation artifacts, and manually
> verified non-code contributions. Commit counts are never used.

---

## Why evidence, not assignment (or commits)?

Counting assignments rewards planning bookkeeping; counting commits rewards one
kind of work (coding) and punishes UX, docs, QA, planning, and review. This tool
instead builds a graph of **evidence** and shows exactly *who did what, how we
know, and in which sprint* — with neutral language throughout.

| Principle | How it's implemented |
|-----------|----------------------|
| Assignment ≠ contribution | Assignees are metadata; they earn **0** points unless they also appear in evidence. |
| Evidence-based credit | PR author → implementation; reviewer → review; substantial comment (> 100 chars) → discussion; design/doc artifact → design/documentation. |
| No commit counting | Commit *authorship* is used only to credit PR co-authors — raw commit counts are never a score input. |
| Manual verification | An `actual_contributors` field (with optional %/type) lets a human map non-code work (Figma/Stitch/docs) to contributors. |
| Resist gaming | Comment-based evidence is capped per member per sprint. |
| Neutral & non-judgemental | Items without evidence are *flagged for manual review* — never labelled lazy/inactive/missing/failed. |
| Identity across tools | GitHub logins ↔ Notion names ↔ ClickUp names are merged via a configurable alias map. |

---

## Quick start

No installation required — it runs on the Python 3.12 standard library.

```bash
cd tools/contribution-analytics
cp .env.example .env          # fill in the tokens you have (all optional)

# Option A — interactive web dashboard
python3 -m contribution_analytics serve
# → open http://127.0.0.1:8777

# Option B — one-shot report to stdout / file
python3 -m contribution_analytics report --format markdown --out report.md
python3 -m contribution_analytics report --format csv  --out report.csv
python3 -m contribution_analytics report --format json
```

Try it immediately against the bundled samples (no tokens needed):

```bash
CLICKUP_EXPORT_PATH=examples/clickup_export_sample.csv \
CONTRIB_MANUAL_OVERRIDES=examples/manual_overrides_sample.json \
  python3 -m contribution_analytics report --format markdown
```

---

## How contribution is determined

For every contribution item (GitHub issue, linked PR, or Notion/ClickUp task):

1. **Link the item to its PRs** — parsed from closing keywords and references
   (`Fixes #32`, `Closes #14`, bare `#7`, or a PR URL on a Notion task).
2. **Collect evidence contributors:**

   | Evidence | Role credited | Points |
   |----------|---------------|-------:|
   | PR author (opened) | implementation | 3 |
   | PR author (merged) | implementation | 3 + 3 |
   | PR commit co-author | implementation | 2 |
   | PR reviewer | review | 4 |
   | PR review comment | review | 1 *(capped 8/sprint)* |
   | Substantial issue/PR comment (> 100 chars) | discussion | 1 *(capped 8/sprint)* |
   | Issue closer / merged-by | implementation / review | 2 / 1 |
   | Manually verified contributor | from stated type | share × 10-pt pool |
   | Notion task owner | *metadata (0 by default)* | 0 |
   | Figma/Stitch link | *metadata; needs manual mapping* | 0 |

3. **Assignees are recorded but never auto-credited.** If an assignee has no
   evidence on an item, they appear under **"Assigned but not evidenced"** and
   the item is flagged for manual review. If a contributor was **not** an
   assignee, the item shows **"Unassigned contributor detected"**.

Weights, caps, and the substantial-comment threshold live in `EvidenceScoring`
(`config.py`).

### Manual override (`actual_contributors`)

Use this to credit non-code work (design in Figma/Stitch, documentation,
coordination) or to correct automatic detection. Two ways to provide it:

- **Per task field** — a Notion property or ClickUp column named
  `Actual Contributors`, using the mini-syntax:

  ```text
  Karen: 70%, UX / QA; Mihai: 30%, backend review
  ```

- **Global file** — a JSON file keyed by item identifier/title (see
  [`examples/manual_overrides_sample.json`](examples/manual_overrides_sample.json)),
  pointed to by `CONTRIB_MANUAL_OVERRIDES`:

  ```json
  { "#32": [{ "name": "Karen", "share": 70, "type": "UX / QA" },
            { "name": "Mihai", "share": 30, "type": "backend review" }] }
  ```

If no percentage is given, the pool is split equally. A manual override is
authoritative for that item (it supersedes automatic evidence and clears the
manual-review flag).

---

## Configuration

All configuration is via environment variables (see [`.env.example`](.env.example)).
Every source is optional and degrades gracefully.

| Variable | Purpose |
|----------|---------|
| `GITHUB_TOKEN` | PAT with repo read access (raises rate limit 60 → 5000/hr; required for private repos). |
| `GITHUB_OWNER` / `GITHUB_REPO` | Repository to analyse. |
| `NOTION_TOKEN` / `NOTION_DATABASE_ID` | Notion integration token + sprint-task board id. |
| `CLICKUP_EXPORT_PATH` | Path to a ClickUp CSV export (*Export → CSV*). |
| `CONTRIB_MANUAL_OVERRIDES` | Path to a manual-overrides JSON file. |
| `CONTRIB_MEMBER_ALIASES` | JSON map `{ "Canonical Name": ["alias1", …] }`, merged over defaults. |
| `CONTRIB_HOST` / `CONTRIB_PORT` | Web server bind address (default `127.0.0.1:8777`). |

---

## Dashboard & report

The **dashboard** (`serve`) shows an evidence-based leaderboard plus an
**Assignment vs Actual Contribution** table with the columns:

> Task · Assigned To · Evidence Contributors · Contribution Type · Evidence
> Source · Points Awarded · Needs Manual Review

with neutral badges: *"Assigned but no contribution evidence found"*,
*"Contributor not assigned"*, *"Manually verified"*, *"Evidence-backed"*, and a
status filter/search.

The **Markdown report** includes the same **Assignment vs Actual Contribution**
table and the verbatim **Participation Caveat**:

> GitHub and Notion assignees were used for planning visibility only. Final
> contribution analysis is based on evidence-backed activity such as PR
> authorship, reviews, comments, design artifacts, documentation updates, and
> manually verified non-code contributions.

---

## Architecture

```
sources/{github,notion,clickup}.py   →  ContributionItem[] + ContributorEvidence[]
classifier.py + sprints.py           →  work_type + sprint per item
evidence.py                          →  ref parsing, manual parsing, points
scoring.py                           →  Report (aggregate evidence, caps, flags)
exporters.py                         →  JSON / CSV / Markdown
server.py + static/index.html        →  dashboard + API
cli.py                               →  `serve` / `report`
```

GitHub is imported first so its PR index can resolve PR links on Notion tasks
(cross-source evidence). Network access is kept out of the pure transformation
functions, which is why the whole thing is unit-testable with plain dicts.

---

## Development

```bash
pip install pytest ruff        # only needed for the test/lint tooling
python3 -m pytest -q           # tests, no network required
python3 -m ruff check .
```

---

## License

AGPL-3.0-or-later — consistent with the EvidenceEU backend. See the repository
root `LICENSE`.
