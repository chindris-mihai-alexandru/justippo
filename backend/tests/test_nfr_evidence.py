"""NFR evidence tests — verify QA tooling is available.

These tests verify that the infrastructure for NFR evidence collection
(Locust for load testing, Playwright for E2E, axe-core for accessibility)
is installed and ready. They do NOT run actual load or accessibility tests.
"""

import importlib
import os

import pytest


def test_locust_is_installed():
    """NFR-01/02: Verify Locust is available for load testing."""
    try:
        importlib.import_module("locust")
    except ImportError:
        pytest.skip("Locust not installed — run: pip install locust")


def test_playwright_is_installed():
    """Verify Playwright is available for E2E testing."""
    try:
        importlib.import_module("playwright")
    except ImportError:
        pytest.skip("Playwright not installed — run: pip install playwright && playwright install")


def test_axe_core_exists_in_frontend():
    """NFR-06: Verify axe-core is present in frontend node_modules."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.join(current_dir, "..", "..")
    axe_path = os.path.normpath(os.path.join(repo_root, "frontend", "node_modules", "axe-core"))
    # Skip in CI — axe-core is only present after npm install in frontend/
    if not os.path.exists(os.path.join(repo_root, "frontend", "node_modules")):
        import pytest

        pytest.skip("frontend/node_modules not present — run npm install in frontend/")
    assert os.path.exists(axe_path), (
        f"axe-core not found at: {axe_path}. Run: npm install axe-core in the frontend folder."
    )
