# Notion ↔ GitHub Issue Sync

GitHub Issues are the source of truth for EvidenceEU user stories. Notion mirrors the story so the team board stays current.

## Notion Database Schema

| Property | Type | Purpose |
|----------|------|---------|
| Name | title | Issue title |
| Status | select | Sprint assignment (Sprint 1/2/3, Product Backlog) |
| Completed | checkbox | Tracks issue completion (synced from GitHub state) |
| GitHub | rich_text | Issue ref in `#N` format (e.g. `#38`, `#43, #44, #26`) |
| Priority | select | Issue priority |
| Description | rich_text | Issue body |
| Tags | multi_select | Labels |
| Assignees | multi_select | Team members |

## Automated Behavior

`sync-github-to-notion.yml` handles GitHub → Notion sync:

- issue opened: creates a Notion page with `Completed = false`
- issue edited/labeled/unlabeled: updates Notion page `Completed` checkbox
- issue closed: sets `Completed = true`
- issue reopened: sets `Completed = false`

`sync-notion-to-github.yml` handles Notion → GitHub status sync:

- Queries Notion for all pages with `Completed = true`
- Extracts issue numbers from `#N` refs in the `GitHub` property
- Closes each referenced GitHub issue (skips already-closed issues)

No task map file is needed — the database is queried directly via the Notion API.

## Secrets

Required:

- `NOTION_TOKEN`: Notion API token used by both workflows

## Design Decision

The `Status` property tracks sprint assignment (`Sprint 1/2/3`, `Product Backlog`). The `Completed` checkbox tracks issue completion separately, preserving sprint information.

## Notes

Both workflows use self-contained Python scripts with identical Notion API helpers (`notion_request`, `notion_query_all`). This duplication is intentional — GitHub Actions workflows are easier to maintain when self-contained.
