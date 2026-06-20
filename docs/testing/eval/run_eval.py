#!/usr/bin/env python3
"""
run_eval.py — EvidenceEU Multilingual RAG Evaluation Runner

Runs the EleutherAI/lm-evaluation-harness against the EvidenceEU FastAPI
SSE endpoint for EN, DE, and FR tasks. Computes exact_match via lm-eval
and ROUGE-L via rouge_score (avoids hf_evaluate multiprocessing hang).
Produces a Markdown report in docs/testing/.

Usage::

    cd evidence-eu
    python docs/testing/eval/run_eval.py [--seed] [--seed-multilingual]

Dependencies:
    - lm-evaluation-harness (v0.4.x)
    - rouge-score
    - requests
    - evidence_eu_model.py (custom LM adapter, auto-registered on import)

Environment:
    EVAL_BASE_URL  — FastAPI base URL (default: http://localhost:8000)
    EVAL_TIMEOUT   — per-query timeout in seconds (default: 30)
    EVAL_SEED      — set to "1" to seed Hindsight before eval (same as --seed)
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# Ensure the custom adapter is importable and registered BEFORE lm_eval
_SCRIPT_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _SCRIPT_DIR.parent.parent.parent
sys.path.insert(0, str(_SCRIPT_DIR))

import evidence_eu_model  # noqa: F401, E402  # registers EvidenceEUModel with lm_eval
from constants import (  # noqa: E402
    DEFAULT_BASE_URL,
    DEFAULT_TIMEOUT,
    LANGUAGES,
    METRIC_KEY_EXACT_MATCH,
    METRIC_KEY_EXACT_MATCH_STDERR,
)
from lm_eval.evaluator import simple_evaluate  # noqa: E402
from lm_eval.tasks import TaskManager  # noqa: E402

try:
    from rouge_score import rouge_scorer as _rouge_scorer

    _ROUGE = _rouge_scorer.RougeScorer(["rouge1", "rougeL"], use_stemmer=True)
except ImportError:
    _ROUGE = None  # type: ignore[assignment]

_EMOJI_PASS = "\u2705"
_EMOJI_FAIL = "\u274c"
_EMOJI_WARN = "\u26a0\ufe0f"

# Suppress noisy lm_eval logs
logging.getLogger("lm_eval").setLevel(logging.WARNING)


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")


def _check_backend_health(base_url: str, timeout: int = 5) -> bool:
    """Quick health check — returns True if backend is reachable."""
    import requests as _requests

    try:
        resp = _requests.get(f"{base_url}/api/v1/health/", timeout=timeout)
        return resp.status_code == 200
    except _requests.RequestException:
        return False


# ── Data loading ────────────────────────────────────────────────────────────


def _load_fixtures(lang: str) -> list[dict[str, str]]:
    """Load QA fixtures for a language from JSONL."""
    fixture_path = _SCRIPT_DIR / "fixtures" / f"qa_{lang}.jsonl"
    items: list[dict[str, str]] = []
    with open(fixture_path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def _compute_rouge(prediction: str, reference: str) -> dict[str, float]:
    """Compute rouge1 and rougeL f-measure scores."""
    if _ROUGE is None:
        return {"rouge1": 0.0, "rougeL": 0.0}
    scores = _ROUGE.score(reference, prediction)
    return {
        "rouge1": scores["rouge1"].fmeasure,
        "rougeL": scores["rougeL"].fmeasure,
    }


# ── lm-eval runner ─────────────────────────────────────────────────────────


def run_lm_eval(
    task: str,
    base_url: str,
    timeout: int,
    output_dir: Path,
) -> dict[str, Any]:
    """Run lm_eval for a single task using the in-process API."""
    include_path = str(_SCRIPT_DIR / "tasks")
    task_manager = TaskManager(include_path=include_path)

    print(f"\n[run_eval] Evaluating task={task} base_url={base_url} timeout={timeout}s")

    results = simple_evaluate(
        model="evidence-eu",
        model_args=f"base_url={base_url}/api/v1/search,timeout={timeout}",
        tasks=[task],
        batch_size=1,
        log_samples=True,
        task_manager=task_manager,
    )

    return results or {}


def extract_metrics(data: dict[str, Any], task: str) -> dict[str, Any]:
    """Pull exact_match from lm-eval results JSON."""
    results = data.get("results", {}).get(task, {})
    return {
        "exact_match": results.get(
            METRIC_KEY_EXACT_MATCH, results.get("exact_match", None)
        ),
        "exact_match_stderr": results.get(
            METRIC_KEY_EXACT_MATCH_STDERR, results.get("exact_match_stderr", None)
        ),
    }


# ── ROUGE post-processing ──────────────────────────────────────────────────


def compute_rouge_for_task(
    lang: str,
    base_url: str,
    timeout: int,
) -> dict[str, float]:
    """
    Re-run the adapter for each fixture query and compute ROUGE scores.
    This avoids the hf_evaluate multiprocessing hang entirely.
    """
    if _ROUGE is None:
        print(f"[run_eval] WARNING: rouge-score not installed, skipping ROUGE for {lang}")
        return {"rouge1": 0.0, "rougeL": 0.0}

    fixtures = _load_fixtures(lang)
    adapter = evidence_eu_model.EvidenceEUModel(
        base_url=f"{base_url}/api/v1/search",
        timeout=timeout,
    )

    rouge1_scores: list[float] = []
    rougeL_scores: list[float] = []

    for item in fixtures:
        query = item["query"]
        expected = item["expected"]
        prediction = adapter._query_sse(query)

        scores = _compute_rouge(prediction, expected)
        rouge1_scores.append(scores["rouge1"])
        rougeL_scores.append(scores["rougeL"])

    avg_r1 = sum(rouge1_scores) / len(rouge1_scores) if rouge1_scores else 0.0
    avg_rl = sum(rougeL_scores) / len(rougeL_scores) if rougeL_scores else 0.0

    return {"rouge1": avg_r1, "rougeL": avg_rl}


# ── Report builder ──────────────────────────────────────────────────────────


def build_report(
    base_url: str,
    timeout: int,
    results_map: dict[str, dict[str, Any]],
    rouge_map: dict[str, dict[str, float]],
) -> str:
    """Build a Markdown report compatible with the existing docs/testing/ format."""
    lines: list[str] = [
        "# Multilingual RAG Evaluation Report",
        "",
        f"**Date:** {_now()}  ",
        f"**Endpoint:** `{base_url}`  ",
        f"**Timeout:** {timeout}s per query  ",
        "**Runner:** `docs/testing/eval/run_eval.py`  ",
        "",
        "## Test Environment",
        "",
        "| Parameter | Value |",
        "|-----------|-------|",
        "| Backend | EvidenceEU FastAPI (SSE streaming) |",
        f"| Endpoint | `{base_url}/api/v1/search/?q=<query>&top_k=5` |",
        f"| Timeout | {timeout}s |",
        f"| Tasks | {', '.join(LANGUAGES.values())} |",
        "| Metric (primary) | exact_match (lm-eval) |",
        "| Metric (secondary) | rouge1, rougeL (rouge_score) |",
        "| Dataset | 10 Q\u221fA pairs per language (cross-lingual) |",
        "",
        "## Results Summary",
        "",
        "| Language | Task | exact_match | rouge1 | rougeL | Pass? | Notes |",
        "|----------|------|-------------|--------|--------|-------|-------|",
    ]
    for lang, task in LANGUAGES.items():
        data = results_map.get(task, {})
        metrics = extract_metrics(data, task) if data else {}
        rouge = rouge_map.get(lang, {})

        em = metrics.get("exact_match")
        r1 = rouge.get("rouge1")
        rl = rouge.get("rougeL")

        em_str = f"{em:.3f}" if em is not None else "0.000"
        r1_str = f"{r1:.3f}" if r1 is not None else "0.000"
        rl_str = f"{rl:.3f}" if rl is not None else "0.000"

        # Pass criteria: exact_match >= 0.5 OR rougeL >= 0.4
        em_val = em if em is not None else 0.0
        rl_val = rl if rl is not None else 0.0
        passed = em_val >= 0.5 or rl_val >= 0.4

        status = _EMOJI_PASS if passed else _EMOJI_FAIL

        notes = ""
        if em_val < 0.3 and rl_val < 0.3:
            notes = f"{_EMOJI_WARN} Underperforms"
        if not data:
            notes = f"{_EMOJI_WARN} No data"

        lines.append(
            f"| {lang.upper()} | {task} | {em_str} | {r1_str} | {rl_str} | {status} | {notes} |"
        )

    lines.extend([
        "",
        "## Pass Criteria",
        "",
        "- **exact_match \u2265 0.50** per language, OR **rougeL \u2265 0.40**  ",
        "- All tasks complete without timeout or HTTP error  ",
        "- No SSE stream parsing failures  ",
        "",
        "## Metric Notes",
        "",
        "- **exact_match** requires exact string match (case/punctuation-insensitive). Strict \u2014 penalizes paraphrased answers.  ",
        "- **rougeL** measures longest common subsequence \u2014 more forgiving for paraphrased or partially correct answers.  ",
        "- When Hindsight contains relevant documents, rougeL should be significantly higher than exact_match.  ",
        "",
        "## Raw Output",
        "",
        "Result JSON files are written to:  ",
        "`docs/testing/eval/outputs/<task>/<timestamp>_results.json`",
        "",
        "## Deviation Notes",
        "",
        "- ROUGE computed via `rouge_score` (not `hf_evaluate`) to avoid multiprocessing pool hang.  ",
        "  See: https://github.com/EleutherAI/lm-evaluation-harness/issues/2890  ",
        "",
        "---",
        "",
        "*This report is auto-generated by `run_eval.py` and fed directly into the "
        "Final D\u0026T document testing section.*",
    ])

    return "\n".join(lines)


# ── Seed helper ─────────────────────────────────────────────────────────────


def seed_hindsight(multilingual: bool = False) -> bool:
    """Seed Hindsight with EU documents via scripts/seed_documents.py."""
    seed_script = _REPO_ROOT / "scripts" / "seed_documents.py"
    if not seed_script.exists():
        print(f"[run_eval] Seed script not found: {seed_script}")
        return False

    cmd = [sys.executable, str(seed_script)]
    if multilingual:
        cmd.append("--multilingual")

    print(f"[run_eval] Seeding Hindsight: {' '.join(cmd)}")
    try:
        result = subprocess.run(
            cmd,
            cwd=str(_REPO_ROOT),
            timeout=600,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"[run_eval] Seed script failed (exit {result.returncode})")
            if result.stderr:
                print(f"[run_eval] stderr: {result.stderr[:500]}")
            return False
        print("[run_eval] Seeding complete")
        return True
    except subprocess.TimeoutExpired:
        print("[run_eval] Seed script timed out after 600s")
        return False
    except Exception as exc:
        print(f"[run_eval] Seed script error: {exc}")
        return False


# ── Main ────────────────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(
        description="EvidenceEU Multilingual RAG Evaluation Runner"
    )
    parser.add_argument(
        "--seed", action="store_true",
        help="Seed Hindsight with EN documents before running eval"
    )
    parser.add_argument(
        "--seed-multilingual", action="store_true",
        help="Seed Hindsight with EN+DE+FR documents before running eval"
    )
    parser.add_argument(
        "--base-url", default=None,
        help=f"FastAPI base URL (default: {DEFAULT_BASE_URL})"
    )
    parser.add_argument(
        "--timeout", type=int, default=None,
        help=f"Per-query timeout in seconds (default: {DEFAULT_TIMEOUT})"
    )
    args = parser.parse_args()

    base_url = args.base_url or os.environ.get("EVAL_BASE_URL", DEFAULT_BASE_URL)
    timeout = args.timeout or int(os.environ.get("EVAL_TIMEOUT", DEFAULT_TIMEOUT))

    # Health check — fail fast if backend is unreachable
    print(f"[run_eval] Checking backend health at {base_url} ...")
    if not _check_backend_health(base_url):
        print(f"[run_eval] ERROR: Backend at {base_url} is unreachable.")
        print("           Start it with: make dev  OR  docker compose up -d backend")
        return 1
    print("[run_eval] Backend OK")

    # Seed Hindsight if requested
    if args.seed or args.seed_multilingual or os.environ.get("EVAL_SEED") == "1":
        multilingual = args.seed_multilingual or os.environ.get("EVAL_SEED") == "1"
        if not seed_hindsight(multilingual=multilingual):
            print("[run_eval] WARNING: Seeding failed, proceeding with existing data")

    output_dir = _SCRIPT_DIR / "outputs"
    output_dir.mkdir(exist_ok=True)

    # Phase 1: lm-eval for exact_match
    results_map: dict[str, dict[str, Any]] = {}
    for lang, task in LANGUAGES.items():
        print(f"\n{'=' * 60}")
        print(f"Running evaluation for language: {lang.upper()}")
        print(f"{'=' * 60}")
        data = run_lm_eval(task, base_url, timeout, output_dir)
        results_map[task] = data

    # Phase 2: ROUGE via rouge_score (separate pass, avoids multiprocessing hang)
    rouge_map: dict[str, dict[str, float]] = {}
    print(f"\n{'=' * 60}")
    print("Computing ROUGE scores (rouge_score) ...")
    print(f"{'=' * 60}")
    for lang in LANGUAGES:
        print(f"  ROUGE {lang.upper()} ...", end=" ", flush=True)
        rouge_map[lang] = compute_rouge_for_task(lang, base_url, timeout)
        r1 = rouge_map[lang]["rouge1"]
        rl = rouge_map[lang]["rougeL"]
        print(f"rouge1={r1:.3f} rougeL={rl:.3f}")

    # Build report
    report_md = build_report(base_url, timeout, results_map, rouge_map)
    report_path = Path("docs/testing/multilingual-eval-report.md")
    report_path.write_text(report_md, encoding="utf-8")
    print(f"\n[run_eval] Report written to: {report_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
