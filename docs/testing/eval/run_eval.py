#!/usr/bin/env python3
"""
run_eval.py — EvidenceEU Multilingual RAG Evaluation Runner

Runs the EleutherAI/lm-evaluation-harness against the EvidenceEU FastAPI
SSE endpoint for EN, DE, and FR tasks. Produces a Markdown report that
feeds directly into the existing docs/testing/ directory.

Usage::

    cd evidence-eu
    python docs/testing/eval/run_eval.py

Dependencies:
    - lm-evaluation-harness (v0.4.x)
    - requests
    - evidence_eu_model.py (custom LM adapter, auto-registered on import)

Environment:
    EVAL_BASE_URL  — FastAPI base URL (default: http://localhost:8000)
    EVAL_TIMEOUT   — per-query timeout in seconds (default: 30)
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

# Ensure the custom adapter is importable and registered BEFORE lm_eval
_SCRIPT_DIR = Path(__file__).resolve().parent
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
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def run_lm_eval(
    task: str,
    base_url: str,
    timeout: int,
    output_dir: Path,
) -> Dict[str, Any]:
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


def extract_metrics(data: Dict[str, Any], task: str) -> Dict[str, Any]:
    """
    Pull exact_match and RougeL (if present) from lm-eval results JSON.

    lm-eval uses comma-separated key names like ``exact_match,none``.
    """
    results = data.get("results", {}).get(task, {})
    return {
        "exact_match": results.get("exact_match,none", results.get("exact_match", None)),
        "exact_match_stderr": results.get("exact_match_stderr,none", results.get("exact_match_stderr", None)),
    }


def build_report(
    base_url: str,
    timeout: int,
    results_map: Dict[str, Dict[str, Any]],
) -> str:
    """
    Build a Markdown report compatible with the existing docs/testing/ format.
    """
    lines: List[str] = [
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
        "| Dataset | 10 Q\u221fA pairs per language (cross-lingual) |",
        "",
        "## Results Summary",
        "",
        "| Language | Task | exact_match | Pass? | Notes |",
        "|----------|------|-------------|-------|-------|",
    ]
    for lang, task in LANGUAGES.items():
        data = results_map.get(task, {})
        metrics = extract_metrics(data, task) if data else {}
        em = metrics.get("exact_match")
        if em is not None:
            em_str = f"{em:.3f}"
            passed = em >= 0.5  # heuristic threshold
        else:
            em_str = "N/A"
            passed = False

        status = _EMOJI_PASS if passed else _EMOJI_FAIL

        notes = ""
        if em is not None and em < 0.3:
            notes = f"{_EMOJI_WARN} Underperforms"
        elif em is None:
            notes = f"{_EMOJI_WARN} No data"

        lines.append(
            f"| {lang.upper()} | {task} | {em_str} | {status} | {notes} |"
        )

    lines.extend([
        "",
        "## Pass Criteria",
        "",
        "- **exact_match \u2265 0.50** per language  ",
        "- All tasks complete without timeout or HTTP error  ",
        "- No SSE stream parsing failures  ",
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


def main() -> int:
    base_url = os.environ.get("EVAL_BASE_URL", DEFAULT_BASE_URL)
    timeout = int(os.environ.get("EVAL_TIMEOUT", DEFAULT_TIMEOUT))

    output_dir = _SCRIPT_DIR / "outputs"
    output_dir.mkdir(exist_ok=True)

    results_map: Dict[str, Dict[str, Any]] = {}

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
