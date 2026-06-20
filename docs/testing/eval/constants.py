"""
constants.py — Shared constants for EvidenceEU RAG evaluation suite.

Single source of truth for metric keys, Hindsight config, and language mappings.
Imported by run_eval.py, evidence_eu_model.py, and scripts/seed_documents.py.
"""

from __future__ import annotations

import os

# ── lm-eval metric keys ─────────────────────────────────────────────────────
# lm-eval v0.4.x uses comma-separated "metric,filter" convention.
# ROUGE via hf_evaluate uses bare key names (rouge1, rougeL, etc.).
METRIC_KEY_EXACT_MATCH = "exact_match,none"
METRIC_KEY_EXACT_MATCH_STDERR = "exact_match_stderr,none"
METRIC_KEY_ROUGE1 = "rouge1"
METRIC_KEY_ROUGEL = "rougeL"

# ── Hindsight config ────────────────────────────────────────────────────────
HINDSIGHT_URL: str = os.getenv("HINDSIGHT_API_URL", "http://localhost:8600")
HINDSIGHT_BANK_ID: str = os.getenv("HINDSIGHT_BANK_ID", "evidence-eu-docs")

# ── Backend config ──────────────────────────────────────────────────────────
DEFAULT_BASE_URL: str = "http://localhost:8000"
DEFAULT_TIMEOUT: int = 30

# ── Language -> task mapping ────────────────────────────────────────────────
LANGUAGES: dict[str, str] = {
    "en": "rag_eval_en",
    "de": "rag_eval_de",
    "fr": "rag_eval_fr",
}
