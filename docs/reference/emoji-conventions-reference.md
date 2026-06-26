# EvidenceEU — Emoji Conventions Reference

> Created: 2026-06-26
> Review: After Sprint 2 and Sprint 3 completion, before capstone submission

## Core Principle

Emojis should be functional, not decorative. If the emoji doesn't add information the text alone cannot convey, leave it out.

## Decision Framework

```
Does the emoji convey information the text alone cannot?
├── Yes (flag = geography, color = status, icon = file type)
│   └── Use it — functional
└── No (rocket = "exciting", checkmark = "good", fire = "popular")
    └── Don't — it's decorative noise
```

## Per-File Policy

| File/Context | Policy | Current State |
|---|---|---|
| README.md | Only EU flag (🇪🇺) in title | Clean — no action needed |
| SRS (docs/requirements.md) | No emojis — formal engineering document | Clean |
| ADRs (docs/adr/) | No emojis — formal technical decisions | Clean |
| Design & Testing doc | No emojis — formal capstone document | Not yet created — enforce on creation |
| AGENTS.md | No emojis — agent instructions | Clean |
| Code comments | Never — comments should read like prose | Clean |
| Test files | Never — formal artifacts | Clean |
| GitHub issues/PRs | Conventional commit prefixes only (feat:, fix:) — no Gitmoji | Clean |
| ClickUp tasks | Emojis OK — team-facing tool, not formal docs | N/A |
| conversations-tracker.md | Color status indicators OK (🟡🔵) — private file | Clean |

## What to Check Before Capstone Submission

1. Scan all `.md` files in `docs/` for decorative emojis
2. Scan all code files (`.py`, `.ts`, `.tsx`) for emojis in comments
3. Verify README has only 🇪🇺 in title
4. Verify GitHub issues/PRs use conventional commits, not Gitmoji
5. Check any new docs created during Sprint 3 (D&T document, demo scripts)

## Quick Scan Command

```bash
# Find all emojis in project files (excluding dependencies)
python3 -c "
import re, os
emoji = re.compile(r'[\U0001F300-\U0001FAFF\U00002702-\U000027B0\U0000FE0F\U0001F1E6-\U0001F1FF\U00002600-\U000026FF]')
skip = {'node_modules', '.git', '__pycache__', '.next', '.turbo', 'storybook-static', '.bun', 'out', '.wrangler', 'python_modules', '.venv', '.venv-workers', '.venv-seed'}
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in skip]
    for f in files:
        if os.path.splitext(f)[1] in {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.pdf', '.zip', '.lock'}:
            continue
        path = os.path.join(root, f)
        try:
            with open(path, encoding='utf-8', errors='ignore') as fh:
                for i, line in enumerate(fh, 1):
                    if emoji.findall(line):
                        print(f'{path}:{i} {line.strip()[:120]}')
        except: pass
"
```

## References

- [Reddit: Do you like a ReadMe with or without emojis?](https://www.reddit.com/r/github/comments/1kcci2h/do_you_like_a_readme_with_or_without_emojis/)
- Professional projects (OpenCode, Cloudflare Workers SDK, Next.js) — no emojis in docs, conventional commits only
