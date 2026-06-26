# Contributing to EvidenceEU

Thank you for your interest in contributing to EvidenceEU!

## Developer Certificate of Origin (DCO)

All contributions require a DCO sign-off. By signing off, you certify that
you have the right to submit the contribution under the project's license.

Add a `Signed-off-by` line to your commit messages:

```
Signed-off-by: Your Name <your.email@example.com>
```

Use `git commit -s` to add the sign-off automatically.

## License

- **Backend & Worker:** AGPL-3.0-or-later (see root `LICENSE`)
- **Frontend:** MIT (see `frontend/LICENSE`)
- **Documentation:** CC-BY-4.0 (see `LICENSES/CC-BY-4.0.txt`)

By contributing, you agree that your contributions will be licensed under
the same license as the component you are modifying.

## Getting Started

```bash
make dev          # Full stack via Docker Compose
make lint         # Ruff (backend) + ESLint (frontend)
make test-backend # pytest
make test-frontend # Vitest
```

See the root `AGENTS.md` for architecture details, constraints, and gotchas.
