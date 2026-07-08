# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared pytest fixtures."""

from __future__ import annotations

from datetime import date

import pytest

from contribution_analytics.config import Settings


@pytest.fixture
def settings() -> Settings:
    """Deterministic settings with a small alias map and the real sprint windows."""

    s = Settings(
        github_owner="chindris-mihai-alexandru",
        github_repo="evidence-eu",
        member_aliases={
            "Mihai Chindriș": ["chindris-mihai-alexandru", "mihai"],
            "Karen Mariano": ["karen", "kmariano"],
            "Ahmed Hassan": ["ahmed", "ahassan"],
            "Akira Dheena": ["akiradheena-pro", "akira"],
        },
        sprints=[
            ("Sprint 1", date(2026, 5, 5), date(2026, 6, 1)),
            ("Sprint 2", date(2026, 6, 2), date(2026, 6, 28)),
            ("Sprint 3", date(2026, 6, 29), date(2026, 7, 12)),
        ],
    )
    return s
