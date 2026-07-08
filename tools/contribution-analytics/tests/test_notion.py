# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from contribution_analytics.config import Settings
from contribution_analytics.sources.github import build_pr_info
from contribution_analytics.sources.notion import (
    events_from_notion_page,
    import_notion_items,
)


def _page(**overrides):
    props = {
        "Name": {"title": [{"plain_text": "Build OCR benchmark suite"}]},
        "Task Status": {"status": {"name": "Done"}},
        "Assignees": {"multi_select": [{"name": "akira"}]},
        "Tags": {"multi_select": [{"name": "qa"}]},
        "Sprint": {"select": {"name": "Sprint 2"}},
    }
    props.update(overrides.pop("properties", {}))
    page = {
        "id": "abc",
        "url": "https://notion.so/abc",
        "last_edited_time": "2026-06-15T00:00:00.000Z",
        "properties": props,
    }
    page.update(overrides)
    return page


def test_owner_is_metadata_not_credit_by_default(settings: Settings):
    item = events_from_notion_page(_page(), settings)
    assert item.assignees == ["Akira Dheena"]
    # No PR link, no manual field → no evidence, flagged for review.
    assert item.needs_manual_review() is True
    assert item.status_note() == "Assigned but not evidenced"


def test_todo_status_ignored(settings: Settings):
    assert events_from_notion_page(_page(properties={"Task Status": {"status": {"name": "To Do"}}}), settings) is None


def test_pr_link_resolves_to_pr_evidence(settings: Settings):
    pr = build_pr_info(
        {"number": 42, "title": "impl", "body": "", "user": {"login": "ahmed"},
         "created_at": "2026-06-10T00:00:00Z", "merged_at": "2026-06-12T00:00:00Z", "labels": []},
        reviews=[{"user": {"login": "karen"}}], commits=[], files=[], review_comments=[],
    )
    page = _page(properties={
        "PR Link": {"type": "url", "url": "https://github.com/x/y/pull/42"},
    })
    item = events_from_notion_page(page, settings, pr_index={42: pr})
    assert "Ahmed Hassan" in item.contributors()
    assert "Karen Mariano" in item.contributors()
    assert item.needs_manual_review() is False


def test_manual_contributor_field(settings: Settings):
    page = _page(properties={
        "Actual Contributors": {"rich_text": [{"plain_text": "Karen: 70%, UX / QA; Mihai: 30%, backend review"}]},
    })
    item = events_from_notion_page(page, settings)
    assert item.manual_override is True
    pts = {e.member: e.points for e in item.evidence}
    assert pts["Karen Mariano"] == 7.0
    assert pts["Mihai Chindriș"] == 3.0


def test_figma_link_recorded_as_metadata(settings: Settings):
    page = _page(properties={
        "Design": {"type": "url", "url": "https://figma.com/file/abc/design"},
    })
    item = events_from_notion_page(page, settings)
    assert any(lbl.startswith("design-links:") for lbl in item.labels)
    # Figma alone (no manual mapping) still needs review.
    assert item.needs_manual_review() is True


def test_import_notion_items_filters_todo(settings: Settings):
    pages = [_page(), _page(properties={"Task Status": {"status": {"name": "To Do"}}})]
    items = import_notion_items(settings, fetch_fn=lambda s: pages)
    assert len(items) == 1
    assert items[0].source == "notion"
