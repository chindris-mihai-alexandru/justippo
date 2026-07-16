# Notion ↔ GitHub Issue Sync

GitHub Issues are the source of truth for EvidenceEU user stories. Notion mirrors the story so the team board stays current.

## Notion Database Schema

| Property | Type | Purpose |
|----------|------|---------|
| Name | title | Issue title |
| Task Status | status | To Do / In Progress / Done (synced from GitHub state) |
| Sprint | select | Sprint assignment (Sprint 1/2/3, Backlog) |
| Completed | checkbox | Legacy — kept for backward compatibility |
| GitHub | rich_text | Issue ref in `#N` format (e.g. `#38`, `#43, #44, #26`) |
| Status | select | **Deprecated** — delete manually, use Sprint instead |
| Priority | select | Issue priority (Critical/High/Medium/Low) |
| Description | rich_text | Issue body |
| Tags | multi_select | Labels |
| Assignees | multi_select | Team members |
| Due Date | date | Task deadline |
| Story Points | select | Estimate (1/2/3/5/8/13) |

## Board Views

The database supports multiple Kanban views:

| View | Group By | URL |
|------|----------|-----|
| Board (default) | — | https://app.notion.com/p/38cbf1cf330681b484d0c68d7fc9505c?v=38cbf1cf330680d3b7db000c67ca4e8d |
| Board by Status | Task Status (To Do / In Progress / Done) | https://app.notion.com/p/38cbf1cf330681b484d0c68d7fc9505c?v=38dbf1cf330681b183fa000c3a30406c |
| Board by Sprint | Sprint (Sprint 1/2/3/Backlog) | https://app.notion.com/p/38cbf1cf330681b484d0c68d7fc9505c?v=38dbf1cf33068105aba3000cd092ec9e |
| My Tasks | Table view (filter by Assignees) | https://app.notion.com/p/38cbf1cf330681b484d0c68d7fc9505c?v=38dbf1cf3306810da3c3000cc6011619 |

## Automated Behavior

`sync-github-to-notion.yml` handles GitHub → Notion sync:

- issue opened: creates a Notion page with `Task Status = In Progress`, `Completed = false`
- issue edited/labeled/unlabeled: updates `Task Status` and `Completed`
- issue closed: sets `Task Status = Done`, `Completed = true`
- issue reopened: sets `Task Status = In Progress`, `Completed = false`

`sync-notion-to-github.yml` handles Notion → GitHub status sync:

- Queries Notion for all pages with `Task Status = Done`
- Extracts issue numbers from `#N` refs in the `GitHub` property
- Closes each referenced GitHub issue (skips already-closed issues)

No task map file is needed — the database is queried directly via the Notion API.

## Secrets

Required:

- `NOTION_TOKEN`: Notion API token used by both workflows

## Design Decision

The `Status` property (select) stores sprint assignment. The `Task Status` property (Notion native status) tracks completion with To Do / In Progress / Done columns. The `Sprint` property was added to preserve sprint info when Status is eventually removed. The `Completed` checkbox is kept for backward compatibility.

## ClickUp Sync (Temporary)

`sync-notion-to-clickup.yml` mirrors Notion → ClickUp:
- Runs every 4 hours + manual dispatch
- Updates status, description, priority on existing ClickUp tasks
- Matches by GitHub issue ref (primary) or normalized task name (fallback)
- Only touches EvidenceEU Capstone folder lists (Sprint 1/2/3, Backlog)
- **Temporary**: remove after capstone submission (regenerate ClickUp API token)

### Secrets

- `CLICKUP_API_TOKEN`: ClickUp personal API token

### Removal

```bash
git rm .github/workflows/sync-notion-to-clickup.yml
# Delete CLICKUP_API_TOKEN from GitHub Secrets
# Regenerate ClickUp API token (invalidate shared one)
```

## Notes

Both workflows use self-contained Python scripts with identical Notion API helpers (`notion_request`, `notion_query_all`). This duplication is intentional — GitHub Actions workflows are easier to maintain when self-contained.
