# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from contribution_analytics.config import (
    Settings,
    canonical_member,
    is_bot,
    is_ignorable_assignee,
)


def test_canonical_member_resolves_aliases(settings: Settings):
    assert canonical_member("chindris-mihai-alexandru", settings.member_aliases) == "Mihai Chindriș"
    assert canonical_member("KAREN", settings.member_aliases) == "Karen Mariano"
    assert canonical_member("akiradheena-pro", settings.member_aliases) == "Akira Dheena"


def test_canonical_member_unknown_falls_back_to_handle(settings: Settings):
    assert canonical_member("some-external-contributor", settings.member_aliases) == (
        "some-external-contributor"
    )
    assert canonical_member("", settings.member_aliases) == "unknown"


def test_is_bot():
    assert is_bot("github-actions[bot]")
    assert is_bot("dependabot[bot]")
    assert is_bot("cursoragent")
    assert not is_bot("karen")


def test_is_ignorable_assignee_filters_team_placeholders():
    # Team-wide placeholder assignees must not become phantom members.
    assert is_ignorable_assignee("All")
    assert is_ignorable_assignee("EVERYONE")
    assert is_ignorable_assignee("Team")
    assert is_ignorable_assignee("")
    assert not is_ignorable_assignee("karen")
    assert not is_ignorable_assignee("Mihai Chindriș")


def test_from_env_defaults(monkeypatch):
    for var in ("GITHUB_TOKEN", "GITHUB_OWNER", "GITHUB_REPO", "CONTRIB_MEMBER_ALIASES"):
        monkeypatch.delenv(var, raising=False)
    s = Settings.from_env()
    assert s.github_owner == "chindris-mihai-alexandru"
    assert s.github_repo == "evidence-eu"
    assert "Mihai Chindriș" in s.member_aliases


def test_from_env_alias_override(monkeypatch):
    monkeypatch.setenv("CONTRIB_MEMBER_ALIASES", '{"Zed": ["z", "zed99"]}')
    s = Settings.from_env()
    assert canonical_member("zed99", s.member_aliases) == "Zed"


def test_load_manual_overrides(tmp_path, settings):
    from contribution_analytics.config import load_manual_overrides

    path = tmp_path / "overrides.json"
    path.write_text(
        '{"#32": [{"name": "karen", "share": 70, "type": "UX / QA"}, "mihai"]}',
        encoding="utf-8",
    )
    overrides = load_manual_overrides(str(path), settings.member_aliases)
    assert "#32" in overrides
    entries = overrides["#32"]
    assert entries[0].name == "Karen Mariano"
    assert entries[0].share == 70
    assert entries[1].name == "Mihai Chindriș"  # bare-string alias resolved


def test_load_manual_overrides_missing_path(settings):
    from contribution_analytics.config import load_manual_overrides

    assert load_manual_overrides("", settings.member_aliases) == {}
    assert load_manual_overrides("/does/not/exist.json", settings.member_aliases) == {}
