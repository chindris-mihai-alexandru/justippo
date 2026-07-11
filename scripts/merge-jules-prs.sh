#!/usr/bin/env bash
# merge-jules-prs.sh — Merge green Jules PRs, skip conflicts, verify main CI
# Usage: ./scripts/merge-jules-prs.sh [--dry-run]
#
# Requires: gh CLI authenticated, jq
# Safety: squash-merge only, deletes branch, skips conflicts and the wiring audit task

set -euo pipefail

DRY_RUN=false
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=true

REPO="chindris-mihai-alexandru/evidence-eu"
MERGED=0
SKIPPED=0
FAILED=0
CONFLICTS=0

echo "=== Jules PR Merge Script ==="
echo "Time: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo

# Get all open PRs
PR_NUMS=$(gh pr list --repo "$REPO" --state open --json number --jq '.[].number')

for PR in $PR_NUMS; do
    # Get PR title and branch
    PR_INFO=$(gh pr view "$PR" --repo "$REPO" --json title,headRefName --jq '"\(.title)\t\(.headRefName)"')
    TITLE=$(echo "$PR_INFO" | cut -f1)
    BRANCH=$(echo "$PR_INFO" | cut -f2)

    # Skip the wiring+visual audit
    if echo "$TITLE" | grep -qi "wiring\|visual audit\|unified audit"; then
        echo "PR #$PR: Skipping (wiring audit task): $TITLE"
        ((SKIPPED++))
        continue
    fi

    # Check CI OK status
    CI_OK=$(gh pr checks "$PR" --repo "$REPO" 2>&1 | grep "CI OK" | awk -F'\t' '{print $2}')

    if [[ "$CI_OK" != "pass" ]]; then
        echo "PR #$PR: Skipping (CI OK=$CI_OK): $TITLE"
        ((SKIPPED++))
        continue
    fi

    # Attempt squash merge
    if $DRY_RUN; then
        echo "PR #$PR: [DRY RUN] Would merge: $TITLE"
        ((MERGED++))
        continue
    fi

    echo -n "PR #$PR: Merging $TITLE ... "
    MERGE_OUTPUT=$(gh pr merge "$PR" --squash --delete-branch 2>&1) || true

    if echo "$MERGE_OUTPUT" | grep -q "merge conflicts\|Base branch was modified"; then
        echo "CONFLICT - needs rebase"
        ((CONFLICTS++))
    elif echo "$MERGE_OUTPUT" | grep -qi "error\|failed"; then
        echo "FAILED: $MERGE_OUTPUT"
        ((FAILED++))
    else
        echo "OK"
        ((MERGED++))
    fi
done

echo
echo "=== Summary ==="
echo "Merged: $MERGED"
echo "Skipped: $SKIPPED"
echo "Conflicts: $CONFLICTS"
echo "Failed: $FAILED"
echo "Time: $(date -u +%Y-%m-%dT%H:%M:%SZ)"

# Verify main CI is green
if ! $DRY_RUN && [[ $MERGED -gt 0 ]]; then
    echo
    echo "=== Verifying main CI ==="
    LATEST_RUN=$(gh run list --repo "$REPO" --branch main --limit 1 --json databaseId --jq '.[0].databaseId')
    if [[ -n "$LATEST_RUN" && "$LATEST_RUN" != "null" ]]; then
        echo "Watching run #$LATEST_RUN ..."
        gh run watch "$LATEST_RUN" --repo "$REPO" --exit-status 2>&1 || echo "WARNING: main CI did not pass cleanly"
    fi
fi
