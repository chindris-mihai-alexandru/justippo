"""
Local translation pipeline tester (no external network).

Uses in-repo OCR sample texts and stubs the m2m100 backend to simulate
typical m2m100 translation behaviors for documentation purposes.

Run from repo root:
  uv run python backend/scripts/translate_test_runner.py

Outputs a markdown report to `docs/translation/m2m100_quality_report.md`.
"""

from __future__ import annotations

import asyncio
import re
from pathlib import Path

from app.services.translation_service import TranslationService
from tests.benchmark.run_ocr_benchmark import _MOCK_MISTRAL_RESPONSES


def _stub_m2m100(text: str, source_lang: str, target_lang: str) -> str:
    """Naive stub to mimic common m2m100 quirks for reporting.

    - Flattens simple tables into CSV-like lines
    - Translates a few legal terms inconsistently
    - Loses column/paragraph boundaries
    """
    t = text
    # Simulate table flattening
    if "|" in t or "Country" in t:
        # collapse newlines and pipe-separated rows into a flowing paragraph
        lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
        t = " ".join(lines)
    # Simulate inconsistent legal term translations
    replacements = {
        "Aufenthaltserlaubnis": "residence permit",
        "Ausländerbehörde": "immigration office",
        "Bescheinigung": "certificate",
        "Attestation de résidence": "residence attestation",
        "Préfecture de Paris": "Prefecture of Paris",
    }
    for k, v in replacements.items():
        t = re.sub(re.escape(k), v, t)

    # Simulate proper noun lowercasing or odd spacing
    t = re.sub(r"(EvidenceEU)", lambda m: m.group(1), t)

    # Indicate simulated translation
    return f"[m2m100 simulated translation]\n{t}"


async def _run_sample(name: str) -> dict:
    sample = _MOCK_MISTRAL_RESPONSES.get(name)
    if not sample:
        return {"name": name, "error": "sample not found"}

    pages = sample.get("pages", [])
    svc = TranslationService()

    # Monkeypatch the instance method
    async def _patched_call(text, source_lang, target_lang, timeout=30):
        return _stub_m2m100(text, source_lang, target_lang)

    svc._call_m2m100 = _patched_call  # type: ignore[attr-defined]

    input_pages = []
    for p in pages:
        input_pages.append({"page": p.get("index", 0), "text": p.get("markdown", "")})

    job = await svc.translate(
        document_id=f"sample-{name}",
        source_language="auto",
        target_language="en",
        pages=input_pages,
    )
    return {"name": name, "status": job.status, "translated_pages": job.translated_pages}


def _write_report(results: list[dict]) -> None:
    out = Path("docs/translation")
    out.mkdir(parents=True, exist_ok=True)
    report = out / "m2m100_quality_report.md"
    lines = [
        "# m2m100 Quality Report (simulated runs)",
        "",
        "This report uses in-repo OCR sample texts and a simulated m2m100 backend to document typical issues.",
        "",
    ]
    for r in results:
        lines.append(f"## Sample: {r['name']}")
        lines.append(f"- Job status: {r.get('status')}")
        lines.append("")
        for p in r.get("translated_pages", []):
            lines.append(f"### Page {p.get('page')}")
            lines.append("```")
            lines.append(p.get("text", ""))
            lines.append("```")
            lines.append("")

    report.write_text("\n".join(lines))
    print(f"Wrote report: {report}")


async def main():
    sample_names = ["03_german_legal", "04_french_admin", "05_table_data", "08_mixed_languages"]
    results = []
    for name in sample_names:
        r = await _run_sample(name)
        results.append(r)

    _write_report(results)


if __name__ == "__main__":
    asyncio.run(main())
