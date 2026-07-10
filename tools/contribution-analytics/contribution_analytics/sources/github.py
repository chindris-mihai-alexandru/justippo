# SPDX-License-Identifier: AGPL-3.0-or-later
"""GitHub data source — evidence-based.

Instead of crediting assignees, this builds a graph of *evidence*:

* issues are linked to the PRs that reference them ("Fixes #32", "Closes #14"),
* PR authors and commit co-authors earn **implementation** credit,
* PR reviewers earn **review** credit,
* substantial issue/PR comments (> N chars) earn **discussion** credit,
* the issue closer / merged-by user earns closing credit,
* assignees are attached as *metadata only*.

Network access (``GitHubClient``) is separated from the pure transformation
functions so the latter are unit-testable with plain dictionaries.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from ..classifier import classify
from ..config import Settings, canonical_member, is_bot, is_ignorable_assignee
from ..evidence import (
    is_substantial_comment,
    lookup_manual_override,
    manual_to_evidence,
    parse_issue_refs,
)
from ..models import (
    ContributionItem,
    ContributorEvidence,
    CreditRole,
    EvidenceSource,
    WorkType,
)
from ..sprints import resolve_sprint
from ._http import request_json

GITHUB_API = "https://api.github.com"


def _parse_ts(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _labels(item: dict[str, Any]) -> list[str]:
    out = []
    for label in item.get("labels", []) or []:
        name = label.get("name") if isinstance(label, dict) else label
        if name:
            out.append(str(name))
    milestone = item.get("milestone")
    if isinstance(milestone, dict) and milestone.get("title"):
        out.append(str(milestone["title"]))
    return out


def _login(obj: dict | None) -> str:
    return (obj or {}).get("login", "") if isinstance(obj, dict) else ""


def _number_from_url(url: str) -> int | None:
    m = re.search(r"/(?:issues|pulls?)/(\d+)", url or "")
    return int(m.group(1)) if m else None


class GitHubClient:
    """Thin GitHub REST client using the standard library."""

    def __init__(self, token: str, owner: str, repo: str):
        self.token = token
        self.owner = owner
        self.repo = repo

    @property
    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _paginate(self, path: str, params: str = "") -> list[dict]:
        results: list[dict] = []
        page = 1
        while True:
            sep = "&" if params else ""
            url = f"{GITHUB_API}{path}?per_page=100&page={page}{sep}{params}"
            status, data, _ = request_json("GET", url, headers=self._headers)
            if status != 200 or not isinstance(data, list) or not data:
                break
            results.extend(data)
            if len(data) < 100:
                break
            page += 1
        return results

    def fetch_issues(self) -> list[dict]:
        return self._paginate(f"/repos/{self.owner}/{self.repo}/issues", "state=all")

    def fetch_pulls(self) -> list[dict]:
        return self._paginate(f"/repos/{self.owner}/{self.repo}/pulls", "state=all")

    def fetch_issue_comments(self) -> list[dict]:
        return self._paginate(f"/repos/{self.owner}/{self.repo}/issues/comments")

    def fetch_pr_review_comments(self) -> list[dict]:
        return self._paginate(f"/repos/{self.owner}/{self.repo}/pulls/comments")

    def fetch_reviews(self, pr_number: int) -> list[dict]:
        return self._paginate(f"/repos/{self.owner}/{self.repo}/pulls/{pr_number}/reviews")

    def fetch_pr_commits(self, pr_number: int) -> list[dict]:
        return self._paginate(f"/repos/{self.owner}/{self.repo}/pulls/{pr_number}/commits")

    def fetch_pr_files(self, pr_number: int) -> list[dict]:
        return self._paginate(f"/repos/{self.owner}/{self.repo}/pulls/{pr_number}/files")


# ── Enriched PR representation ────────────────────────────────────────────────


@dataclass(slots=True)
class PRInfo:
    number: int
    title: str
    url: str
    author: str
    merged: bool
    merged_by: str
    created_at: datetime | None
    merged_at: datetime | None
    labels: list[str]
    referenced_issues: set[int]
    reviewers: list[str] = field(default_factory=list)
    commit_authors: list[str] = field(default_factory=list)
    files_changed: int = 0
    review_comments: list[dict] = field(default_factory=list)


def build_pr_info(
    pr: dict,
    reviews: list[dict],
    commits: list[dict],
    files: list[dict],
    review_comments: list[dict],
) -> PRInfo:
    """Assemble an enriched :class:`PRInfo` from raw GitHub payloads."""

    number = int(pr.get("number"))
    body = f"{pr.get('title', '')}\n{pr.get('body', '') or ''}"
    author = _login(pr.get("user"))

    reviewers: list[str] = []
    for review in reviews:
        who = _login(review.get("user"))
        if who and who != author and not is_bot(who) and who not in reviewers:
            reviewers.append(who)

    commit_authors: list[str] = []
    for commit in commits:
        who = _login(commit.get("author")) or (
            (commit.get("commit", {}).get("author", {}) or {}).get("name", "")
        )
        if who and who != author and not is_bot(who) and who not in commit_authors:
            commit_authors.append(who)

    return PRInfo(
        number=number,
        title=pr.get("title", "") or "",
        url=pr.get("html_url", "") or f"#{number}",
        author=author,
        merged=pr.get("merged_at") is not None,
        merged_by=_login(pr.get("merged_by")),
        created_at=_parse_ts(pr.get("created_at")),
        merged_at=_parse_ts(pr.get("merged_at")),
        labels=_labels(pr),
        referenced_issues=parse_issue_refs(body),
        reviewers=reviewers,
        commit_authors=commit_authors,
        files_changed=len(files),
        review_comments=review_comments,
    )


def pr_evidence(pr: PRInfo, settings: Settings) -> list[ContributorEvidence]:
    """Evidence produced *by the PR itself* (author, commits, reviews, merge)."""

    sc = settings.scoring
    aliases = settings.member_aliases
    out: list[ContributorEvidence] = []

    if pr.author and not is_bot(pr.author):
        pts = sc.pr_author + (sc.pr_author_merged_bonus if pr.merged else 0.0)
        detail = "merged PR" if pr.merged else "opened PR"
        if pr.files_changed:
            detail += f", {pr.files_changed} file(s) changed"
        out.append(
            ContributorEvidence(
                member=canonical_member(pr.author, aliases),
                role=CreditRole.IMPLEMENTATION,
                source=EvidenceSource.PR_AUTHOR,
                detail=f"PR #{pr.number}: {detail}",
                reference=pr.url,
                timestamp=pr.merged_at or pr.created_at,
                points=pts,
                raw_actor=pr.author,
            )
        )

    for who in pr.commit_authors:
        out.append(
            ContributorEvidence(
                member=canonical_member(who, aliases),
                role=CreditRole.IMPLEMENTATION,
                source=EvidenceSource.PR_COMMIT,
                detail=f"commits in PR #{pr.number}",
                reference=pr.url,
                timestamp=pr.merged_at or pr.created_at,
                points=sc.pr_commit_coauthor,
                raw_actor=who,
            )
        )

    for who in pr.reviewers:
        out.append(
            ContributorEvidence(
                member=canonical_member(who, aliases),
                role=CreditRole.REVIEW,
                source=EvidenceSource.PR_REVIEW,
                detail=f"reviewed PR #{pr.number}",
                reference=pr.url,
                points=sc.pr_review,
                raw_actor=who,
            )
        )

    for comment in pr.review_comments:
        who = _login(comment.get("user"))
        if not who or is_bot(who):
            continue
        out.append(
            ContributorEvidence(
                member=canonical_member(who, aliases),
                role=CreditRole.REVIEW,
                source=EvidenceSource.PR_REVIEW_COMMENT,
                detail=f"review comment on PR #{pr.number}",
                reference=comment.get("html_url", pr.url),
                timestamp=_parse_ts(comment.get("created_at")),
                points=sc.pr_review_comment,
                raw_actor=who,
            )
        )

    if pr.merged_by and not is_bot(pr.merged_by) and pr.merged_by != pr.author:
        out.append(
            ContributorEvidence(
                member=canonical_member(pr.merged_by, aliases),
                role=CreditRole.REVIEW,
                source=EvidenceSource.MERGED_BY,
                detail=f"merged PR #{pr.number}",
                reference=pr.url,
                timestamp=pr.merged_at,
                points=sc.merged_by,
                raw_actor=pr.merged_by,
            )
        )

    return out


def comment_evidence(
    comments: list[dict], settings: Settings
) -> list[ContributorEvidence]:
    """Discussion evidence from *substantial* issue/PR conversation comments."""

    sc = settings.scoring
    out: list[ContributorEvidence] = []
    for comment in comments:
        who = _login(comment.get("user"))
        if not who or is_bot(who):
            continue
        if not is_substantial_comment(comment.get("body", ""), sc):
            continue
        out.append(
            ContributorEvidence(
                member=canonical_member(who, settings.member_aliases),
                role=CreditRole.DISCUSSION,
                source=EvidenceSource.ISSUE_COMMENT,
                detail="substantial discussion comment",
                reference=comment.get("html_url", ""),
                timestamp=_parse_ts(comment.get("created_at")),
                points=sc.issue_comment,
                raw_actor=who,
            )
        )
    return out


def _apply_manual_override(item: ContributionItem, settings: Settings) -> None:
    identifiers = [item.identifier, item.title]
    manual = lookup_manual_override(identifiers, settings.manual_overrides)
    if manual:
        item.evidence = manual_to_evidence(manual, settings.scoring, item.url)
        item.manual_override = True


def build_issue_item(
    issue: dict,
    linked_prs: list[PRInfo],
    issue_comments: list[dict],
    settings: Settings,
) -> ContributionItem:
    number = int(issue.get("number"))
    title = issue.get("title", "") or ""
    labels = _labels(issue)
    created = _parse_ts(issue.get("created_at"))
    closed = _parse_ts(issue.get("closed_at"))
    assignees = [
        canonical_member(a.get("login", ""), settings.member_aliases)
        for a in issue.get("assignees", []) or []
        if a.get("login") and not is_bot(a.get("login", "")) and not is_ignorable_assignee(a.get("login", ""))
    ]

    item = ContributionItem(
        source="github",
        kind="issue",
        identifier=f"#{number}",
        title=title,
        url=issue.get("html_url", "") or f"#{number}",
        state=issue.get("state", ""),
        sprint=resolve_sprint(labels, closed or created, settings.sprints),
        work_type=classify(title, labels),
        labels=labels,
        assignees=assignees,
        linked_prs=[f"PR#{pr.number}" for pr in linked_prs],
    )

    for pr in linked_prs:
        item.evidence.extend(pr_evidence(pr, settings))
    item.evidence.extend(comment_evidence(issue_comments, settings))

    # Issue closer (when GitHub includes closed_by and it isn't already credited).
    closer = _login(issue.get("closed_by"))
    if closer and not is_bot(closer):
        credited = {ev.raw_actor for ev in item.evidence}
        if closer not in credited:
            item.evidence.append(
                ContributorEvidence(
                    member=canonical_member(closer, settings.member_aliases),
                    role=CreditRole.IMPLEMENTATION,
                    source=EvidenceSource.ISSUE_CLOSER,
                    detail=f"closed issue #{number}",
                    reference=item.url,
                    timestamp=closed,
                    points=settings.scoring.issue_closer,
                    raw_actor=closer,
                )
            )

    _apply_manual_override(item, settings)
    return item


def build_pr_item(
    pr: PRInfo, pr_comments: list[dict], settings: Settings
) -> ContributionItem:
    """Item for a PR that references no issue (so its work isn't lost)."""

    item = ContributionItem(
        source="github",
        kind="pull_request",
        identifier=f"PR#{pr.number}",
        title=pr.title,
        url=pr.url,
        state="merged" if pr.merged else "open",
        sprint=resolve_sprint(pr.labels, pr.merged_at or pr.created_at, settings.sprints),
        work_type=classify(pr.title, pr.labels),
        labels=pr.labels,
        assignees=[],
        linked_prs=[f"PR#{pr.number}"],
    )
    item.evidence.extend(pr_evidence(pr, settings))
    item.evidence.extend(comment_evidence(pr_comments, settings))
    _apply_manual_override(item, settings)
    return item


def import_github(
    settings: Settings, client: GitHubClient | None = None
) -> tuple[list[ContributionItem], dict[int, PRInfo]]:
    """Fetch GitHub data and return ``(items, pr_index)``.

    ``pr_index`` (PR number → :class:`PRInfo`) is exposed so the Notion source
    can resolve PR links on tasks to real PR evidence.
    """

    if client is None:
        if not settings.github_owner or not settings.github_repo:
            return [], {}
        client = GitHubClient(settings.github_token, settings.github_owner, settings.github_repo)

    raw_issues = client.fetch_issues()
    raw_pulls = client.fetch_pulls()

    # Group repo-wide comments by their issue/PR number.
    issue_comments_by_num: dict[int, list[dict]] = {}
    for c in client.fetch_issue_comments():
        num = _number_from_url(c.get("issue_url", "") or c.get("html_url", ""))
        if num is not None:
            issue_comments_by_num.setdefault(num, []).append(c)

    review_comments_by_pr: dict[int, list[dict]] = {}
    for c in client.fetch_pr_review_comments():
        num = _number_from_url(c.get("pull_request_url", "") or c.get("html_url", ""))
        if num is not None:
            review_comments_by_pr.setdefault(num, []).append(c)

    # Enrich every PR with reviews/commits/files/review-comments.
    prs: dict[int, PRInfo] = {}
    for pr in raw_pulls:
        number = int(pr.get("number"))
        prs[number] = build_pr_info(
            pr,
            client.fetch_reviews(number),
            client.fetch_pr_commits(number),
            client.fetch_pr_files(number),
            review_comments_by_pr.get(number, []),
        )

    # Map issue number -> linked PRs.
    issue_to_prs: dict[int, list[PRInfo]] = {}
    for pr in prs.values():
        for issue_num in pr.referenced_issues:
            issue_to_prs.setdefault(issue_num, []).append(pr)

    items: list[ContributionItem] = []
    linked_pr_numbers: set[int] = set()

    for issue in raw_issues:
        if issue.get("pull_request"):
            continue  # PRs handled below
        number = int(issue.get("number"))
        linked = issue_to_prs.get(number, [])
        for pr in linked:
            linked_pr_numbers.add(pr.number)
        items.append(
            build_issue_item(issue, linked, issue_comments_by_num.get(number, []), settings)
        )

    # PRs not linked to any issue get their own item.
    for number, pr in prs.items():
        if number in linked_pr_numbers:
            continue
        items.append(build_pr_item(pr, issue_comments_by_num.get(number, []), settings))

    return items, prs


def import_github_items(
    settings: Settings, client: GitHubClient | None = None
) -> list[ContributionItem]:
    """Convenience wrapper returning only the items (used in tests)."""
    return import_github(settings, client)[0]


__all__ = [
    "GitHubClient",
    "PRInfo",
    "build_issue_item",
    "build_pr_info",
    "build_pr_item",
    "comment_evidence",
    "import_github",
    "import_github_items",
    "pr_evidence",
    "WorkType",
]
