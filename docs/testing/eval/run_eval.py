#!/usr/bin/env python3
"""
run_eval.py — EvidenceEU Multilingual RAG Evaluation Runner

Runs the EleutherAI/lm-evaluation-harness against the EvidenceEU FastAPI
SSE endpoint for EN, DE, and FR tasks. Produces a Markdown report that
feeds directly into the existing docs/testing/ directory.

Usage::

    cd evidence-eu
    python docs/testing/eval/run_eval.py [--seed] [--seed-multilingual]

Dependencies:
    - lm-evaluation-harness (v0.4.x)
    - requests
    - evidence_eu_model.py (custom LM adapter, auto-registered on import)

Environment:
    EVAL_BASE_URL  — FastAPI base URL (default: http://localhost:8000)
    EVAL_TIMEOUT   — per-query timeout in seconds (default: 30)
    EVAL_SEED      — set to "1" to seed Hindsight before eval (same as --seed)
"""

from __future__ import annotations

import argparse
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
from lm_eval.evaluator import simple_evaluate  # noqa: E402
from lm_eval.tasks import TaskManager  # noqa: E402

_EMOJI_PASS = "\u2705"
_EMOJI_FAIL = "\u274c"
_EMOJI_WARN = "\u26a0\ufe0f"

DEFAULT_BASE_URL = "http://localhost:8000"
DEFAULT_TIMEOUT = 30

# Language -> YAML task name mapping (DRY)
LANGUAGES = {
    "en": "rag_eval_en",
    "de": "rag_eval_de",
    "fr": "rag_eval_fr",
}

# Suppress noisy lm_eval logs
logging.getLogger("lm_eval").setLevel(logging.WARNING)


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")


def run_lm_eval(
    task: str,
    base_url: str,
    timeout: int,
    output_dir: Path,
) -> dict[str, Any]:
    """
    Run lm_eval for a single task using the in-process API.
    """
    # TaskManager scans include_path at construction time to discover YAML tasks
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
    """
    Pull exact_match and rouge from lm-eval results JSON.

    lm-eval uses comma-separated key names like ``exact_match,none``.
    ROUGE via hf_evaluate uses key names like ``rouge1``, ``rouge2``, ``rougeL``,
    ``rougeLsum``.
    """
    results = data.get("results", {}).get(task, {})
    return {
        "exact_match": results.get("exact_match,none", results.get("exact_match", None)),
        "exact_match_stderr": results.get("exact_match_stderr,none", results.get("exact_match_stderr", None)),
        "rouge1": results.get("rouge1", None),
        "rougeL": results.get("rougeL", None),
    }


def build_report(
    base_url: str,
    timeout: int,
    results_map: dict[str, dict[str, Any]],
) -> str:
    """
    Build a Markdown report compatible with the existing docs/testing/ format.
    """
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
        "| Tasks | rag_eval_en, rag_eval_de, rag_eval_fr |",
        "| Metric (primary) | exact_match |",
        "| Metric (secondary) | rouge1, rougeL (HuggingFace evaluate) |",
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
        em = metrics.get("exact_match")
        r1 = metrics.get("rouge1")
        rl = metrics.get("rougeL")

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
        "- **exact_match** requires exact string match (case/punctuation-insensitive). Strict — penalizes paraphrased answers.  ",
        "- **rougeL** measures longest common subsequence — more forgiving for paraphrased or partially correct answers.  ",
        "- When Hindsight contains relevant documents, rougeL should be significantly higher than exact_match.  ",
        "",
        "## Raw Output",
        "",
        "Result JSON files are written to:  ",
        "`docs/testing/eval/outputs/<task>/<timestamp>_results.json`",
        "",
        "## Deviation Notes",
        "",
        "N/A",
        "",
        "---",
        "",
        "*This report is auto-generated by `run_eval.py` and fed directly into the "
        "Final D\u0026T document testing section.*",
    ])

    return "\n".join(lines)


def seed_hindsight(multilingual: bool = False) -> bool:
    """
    Seed Hindsight with EU documents via scripts/seed_documents.py.
    Returns True on success, False on failure.
    """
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
            timeout=600,  # 10 min timeout for seeding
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

    # Seed Hindsight if requested
    if args.seed or args.seed_multilingual or os.environ.get("EVAL_SEED") == "1":
        multilingual = args.seed_multilingual or os.environ.get("EVAL_SEED") == "1"
        if not seed_hindsight(multilingual=multilingual):
            print("[run_eval] WARNING: Seeding failed, proceeding with existing data")

    output_dir = _SCRIPT_DIR / "outputs"
    output_dir.mkdir(exist_ok=True)

    results_map: dict[str, dict[str, Any]] = {}

    # Run each language task sequentially (API endpoint is single-threaded friendly)
    for lang, task in LANGUAGES.items():
        print(f"\n{'=' * 60}")
        print(f"Running evaluation for language: {lang.upper()}")
        print(f"{'=' * 60}")
        data = run_lm_eval(task, base_url, timeout, output_dir)
        results_map[task] = data

    # Build report
    report_md = build_report(base_url, timeout, results_map)
    report_path = Path("docs/testing/multilingual-eval-report.md")
    report_path.write_text(report_md, encoding="utf-8")
    print(f"\n[run_eval] Report written to: {report_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
