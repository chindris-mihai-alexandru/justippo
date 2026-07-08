# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from contribution_analytics.config import Settings
from contribution_analytics.models import CreditRole, EvidenceSource
from contribution_analytics.sources.github import (
    GitHubClient,
    build_issue_item,
    build_pr_info,
    comment_evidence,
    import_github,
    pr_evidence,
)


def _pr(number=42, author="ahmed", merged=True, body="Fixes #10", **over):
    pr = {
        "number": number,
        "title": over.get("title", "Add translation endpoint"),
        "body": body,
        "user": {"login": author},
        "labels": over.get("labels", [{"name": "backend"}]),
        "created_at": "2026-06-10T00:00:00Z",
        "merged_at": "2026-06-12T00:00:00Z" if merged else None,
        "merged_by": {"login": over.get("merged_by", "mihai")} if merged else None,
        "html_url": f"https://github.com/x/y/pull/{number}",
    }
    return pr


def test_pr_info_parses_refs_and_reviewers():
    info = build_pr_info(
        _pr(body="Closes #10 and touches #11"),
        reviews=[{"user": {"login": "karen"}}, {"user": {"login": "karen"}}],
        commits=[{"author": {"login": "akira"}}, {"author": {"login": "ahmed"}}],
        files=[{"filename": "a.py"}, {"filename": "b.py"}],
        review_comments=[],
    )
    assert info.referenced_issues == {10, 11}
    assert info.reviewers == ["karen"]  # deduped
    assert info.commit_authors == ["akira"]  # author (ahmed) excluded
    assert info.files_changed == 2


def test_pr_evidence_roles(settings: Settings):
    info = build_pr_info(
        _pr(), reviews=[{"user": {"login": "karen"}}], commits=[], files=[], review_comments=[]
    )
    ev = pr_evidence(info, settings)
    by_source = {e.source: e for e in ev}
    assert by_source[EvidenceSource.PR_AUTHOR].member == "Ahmed Hassan"
    assert by_source[EvidenceSource.PR_AUTHOR].role is CreditRole.IMPLEMENTATION
    # merged PR author gets base + merged bonus (3 + 3).
    assert by_source[EvidenceSource.PR_AUTHOR].points == 6.0
    assert by_source[EvidenceSource.PR_REVIEW].member == "Karen Mariano"
    assert by_source[EvidenceSource.MERGED_BY].member == "Mihai Chindriș"


def test_unmerged_pr_author_no_bonus(settings: Settings):
    info = build_pr_info(_pr(merged=False), reviews=[], commits=[], files=[], review_comments=[])
    ev = pr_evidence(info, settings)
    author_ev = next(e for e in ev if e.source == EvidenceSource.PR_AUTHOR)
    assert author_ev.points == 3.0


def test_issue_item_links_pr_evidence_not_assignee(settings: Settings):
    # Issue assigned to Akira, but the actual PR was authored by Ahmed and
    # reviewed by Karen — Akira has no evidence on this item.
    issue = {
        "number": 10,
        "title": "Translation endpoint",
        "labels": [{"name": "backend"}],
        "state": "closed",
        "user": {"login": "mihai"},
        "assignees": [{"login": "akira"}],
        "created_at": "2026-06-01T00:00:00Z",
        "closed_at": "2026-06-12T00:00:00Z",
        "html_url": "https://github.com/x/y/issues/10",
    }
    pr = build_pr_info(_pr(), reviews=[{"user": {"login": "karen"}}], commits=[], files=[], review_comments=[])
    item = build_issue_item(issue, [pr], [], settings)
    assert item.assignees == ["Akira Dheena"]  # metadata only
    contributors = item.contributors()
    assert "Ahmed Hassan" in contributors  # PR author credited
    assert "Karen Mariano" in contributors  # reviewer credited
    assert "Mihai Chindriș" in contributors  # merged the PR
    # Akira was assigned but shows no evidence on this item → flagged neutrally.
    assert "Akira Dheena" in item.assigned_without_evidence()
    assert item.status_note() == "Unassigned contributor detected"


def test_issue_without_evidence_needs_review(settings: Settings):
    issue = {
        "number": 99,
        "title": "Investigate flaky test",
        "labels": [],
        "state": "open",
        "user": {"login": "akira"},
        "assignees": [{"login": "akira"}],
        "created_at": "2026-06-01T00:00:00Z",
    }
    item = build_issue_item(issue, [], [], settings)
    assert item.needs_manual_review() is True
    assert item.status_note() == "Assigned but not evidenced"


def test_substantial_comment_threshold(settings: Settings):
    short = {"user": {"login": "karen"}, "body": "lgtm", "created_at": "2026-06-01T00:00:00Z"}
    long = {"user": {"login": "karen"}, "body": "x" * 150, "created_at": "2026-06-01T00:00:00Z"}
    ev = comment_evidence([short, long], settings)
    assert len(ev) == 1
    assert ev[0].role is CreditRole.DISCUSSION


def test_manual_override_supersedes_evidence(settings: Settings):
    from contribution_analytics.models import ManualContribution

    settings.manual_overrides = {
        "#10": [
            ManualContribution("Karen Mariano", 70, "UX / QA"),
            ManualContribution("Mihai Chindriș", 30, "review"),
        ]
    }
    issue = {"number": 10, "title": "t", "labels": [], "state": "closed",
             "user": {"login": "ahmed"}, "assignees": [], "created_at": "2026-06-01T00:00:00Z"}
    pr = build_pr_info(_pr(), reviews=[], commits=[], files=[], review_comments=[])
    item = build_issue_item(issue, [pr], [], settings)
    assert item.manual_override is True
    assert set(item.contributors()) == {"Karen Mariano", "Mihai Chindriș"}
    # 70/30 split of the manual pool (10) = 7 / 3.
    pts = {e.member: e.points for e in item.evidence}
    assert pts["Karen Mariano"] == 7.0
    assert pts["Mihai Chindriș"] == 3.0


class _FakeClient(GitHubClient):
    def __init__(self):
        super().__init__("", "o", "r")

    def fetch_issues(self):
        return [{
            "number": 10, "title": "Translation endpoint", "labels": [{"name": "backend"}],
            "state": "closed", "user": {"login": "mihai"}, "assignees": [{"login": "mihai"}],
            "created_at": "2026-06-01T00:00:00Z", "closed_at": "2026-06-12T00:00:00Z",
        }]

    def fetch_pulls(self):
        return [_pr(number=42, body="Fixes #10"), _pr(number=50, body="no refs here", author="karen")]

    def fetch_issue_comments(self):
        return []

    def fetch_pr_review_comments(self):
        return []

    def fetch_reviews(self, n):
        return [{"user": {"login": "akira"}}] if n == 42 else []

    def fetch_pr_commits(self, n):
        return []

    def fetch_pr_files(self, n):
        return []


def test_import_github_links_and_standalone(settings: Settings):
    items, pr_index = import_github(settings, client=_FakeClient())
    assert set(pr_index.keys()) == {42, 50}
    kinds = {i.identifier: i.kind for i in items}
    assert kinds["#10"] == "issue"
    assert kinds["PR#50"] == "pull_request"  # unlinked PR becomes its own item
    assert "PR#42" not in kinds  # PR 42 linked to #10, no standalone item
    issue = next(i for i in items if i.identifier == "#10")
    assert "Ahmed Hassan" in issue.contributors()  # PR#42 author
    assert "Akira Dheena" in issue.contributors()  # PR#42 reviewer
