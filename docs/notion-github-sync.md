# Notion ↔ GitHub Issue Sync

GitHub Issues are the source of truth for EvidenceEU user stories. Notion mirrors the story so the team board stays current.

## Notion Database Schema

| Property | Type | Purpose |
|----------|------|---------|
| Name | title | Issue title |
| Status | select | Maps to GitHub state (Done, In Progress, etc.) |
| GitHub | rich_text | Link back to the GitHub issue |
| Priority | select | Issue priority |
| Description | rich_text | Issue body |
| Tags | multi_select | Labels |
| Assignees | multi_select | Team members |

## Automated Behavior

`sync-github-to-notion.yml` handles GitHub → Notion sync:

- issue opened: creates a Notion page
- issue edited/labeled/unlabeled: updates Notion page status
- issue closed: sets Notion status to `Done`
- issue reopened: sets Notion status to `In Progress`

`sync-notion-to-github.yml` handles Notion → GitHub status sync:

- Queries Notion for all pages with Status `Done`
- Closes the corresponding GitHub issue via the `GitHub` property URL

No task map file is needed — the database is queried directly via the Notion API.

## Secrets

Required:

- `NOTION_TOKEN`: Notion API token used by both workflows

## Notes

The shared API helpers are in `.github/notion-api.sh` (DRY principle — used by both workflows).
