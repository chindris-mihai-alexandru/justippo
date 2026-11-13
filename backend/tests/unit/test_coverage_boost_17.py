"""Coverage boost batch 17 — pdf_reference_translation_service error paths
and ocr_service error paths."""

from __future__ import annotations

import pytest

# ─── pdf_reference_translation_service: error paths ──────────

class TestPDFReferenceTranslationErrors:
    def test_polygon_height_returns_none_for_single_point(self) -> None:
        from app.services.pdf_reference_translation_service import _polygon_height

        result = _polygon_height([{"x": 0}, {"x": 1, "y": 5}])
        assert result is None

    def test_polygon_height_returns_none_for_empty_list(self) -> None:
        from app.services.pdf_reference_translation_service import _polygon_height

        result = _polygon_height([])
        assert result is None

    def test_polygon_height_returns_height_for_valid_points(self) -> None:
        from app.services.pdf_reference_translation_service import _polygon_height

        result = _polygon_height([{"x": 0, "y": 0}, {"x": 1, "y": 10}])
        assert result == 10.0


