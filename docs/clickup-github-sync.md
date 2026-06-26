# ClickUp ↔ GitHub Issue Sync

GitHub Issues are the source of truth for EvidenceEU user stories. ClickUp mirrors the story so the team board stays current.

## Creating or Updating User Stories

1. Create a GitHub issue with the **User Story** template.
2. Keep the title and issue body current; those sync into the ClickUp task name and description.
3. Use `sprint-2` only for Sprint 2 work. Sprint 3 is the default.
4. Use labels such as `frontend`, `backend`, `docs`, `qa`, `bug`, or `enhancement`; these are added to ClickUp as tags.
5. Use the priority dropdown in the issue template, or add a `priority-urgent`, `priority-high`, `priority-normal`, or `priority-low` label.

## Automated Behavior

`sync-user-stories-to-clickup.yml` handles GitHub → ClickUp sync:

- issue opened: creates a ClickUp task
- issue edited/labeled/unlabeled: updates ClickUp title, description, priority, and tags
- issue closed: sets ClickUp status to `complete`
- issue reopened: sets ClickUp status to `to do`
- new ClickUp task ID: written back to GitHub as a hidden marker comment

`sync-clickup-reverse.yml` handles ClickUp → GitHub status sync:

- ClickUp task set to `complete` or `closed`: closes the mapped GitHub issue

## Secrets

Required:

- `CLICKUP_TOKEN`: ClickUp API token used by both workflows

Optional:

- `CLICKUP_ASSIGNEE_MAP`: JSON object mapping GitHub usernames to ClickUp numeric user IDs.

Example:

```json
{
  "karenmariano": 12345678,
  "teammate-github-login": 87654321
}
```

Assignee sync is additive. The workflow adds mapped ClickUp assignees but does not remove manually assigned ClickUp users.

## Notes

Labels are synced additively into ClickUp tags so teammate-added ClickUp tags are not removed. The legacy static map in `.github/clickup-task-map.sh` remains supported for older tasks.
