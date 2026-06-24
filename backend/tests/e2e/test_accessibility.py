# === LIVE TESTING COMMANDS (once frontend is deployed) ===
# For local dev:
# pytest tests/e2e/test_accessibility.py --headed
#
# For staging environment:
# pytest tests/e2e/test_accessibility.py --headed --base-url https://your-staging-frontend.com
#
# To generate HTML report:
# pytest tests/e2e/test_accessibility.py --headed --html=reports/accessibility-report.html --self-contained-html

import json
import os

import pytest

try:
    from playwright.sync_api import Page
except ImportError:
    pytest.skip(
        "playwright not installed — run: pip install playwright && playwright install",
        allow_module_level=True,
    )


def test_homepage_accessibility(page: Page):
    """NFR-06: Ensure homepage meets WCAG 2.1 AA standards."""

    # Navigate to your deployed frontend URL
    # Replace with actual staging URL once Ahmed deploys
    page.goto("http://localhost:3000")  # Local dev server for now

    # Wait for page to fully load
    page.wait_for_load_state("networkidle")

    # Inject axe-core into the page
    page.add_script_tag(path="../frontend/node_modules/axe-core/axe.min.js")

    # Run accessibility check
    violations = page.evaluate(
        """() => {
        return axe.run().then(results => results.violations);
    }"""
    )

    # Save raw results for documentation
    report_path = "reports/accessibility-report.json"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w") as f:
        json.dump(violations, f, indent=2)

    # Filter for serious violations (critical + serious)
    serious_violations = [v for v in violations if v["impact"] in ["critical", "serious"]]

    # Assert no serious violations
    assert len(serious_violations) == 0, (
        f"Serious accessibility violations found: {json.dumps(serious_violations, indent=2)}"
    )

    print(
        f"✅ Accessibility check passed. Found {len(violations)} total violations (none serious)."
    )
