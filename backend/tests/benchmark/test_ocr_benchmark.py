"""Expose the existing offline benchmark suite to normal pytest discovery."""

from .run_ocr_benchmark import TestOCRBenchmark, TestOCRBenchmarkWithDiskFixtures

__all__ = ["TestOCRBenchmark", "TestOCRBenchmarkWithDiskFixtures"]
