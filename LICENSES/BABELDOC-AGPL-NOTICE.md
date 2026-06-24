# BabelDOC AGPL Notice

EvidenceEU keeps BabelDOC isolated in `sidecars/babeldoc/` as a separate Docker
runtime. The Cloudflare Python Worker backend must not import BabelDOC directly.

Current status:

- The sidecar HTTP wrapper and tests are part of this repository.
- The sidecar image installs `BabelDOC==0.6.3` inside the isolated container.
- BabelDOC is licensed AGPL-3.0.
- Distribution guidance is pending the team decision tracked by GitHub #42 and
  ADR-008.

Operational boundary:

- EvidenceEU backend code communicates with the sidecar only over HTTP.
- BabelDOC dependencies stay out of `backend/pyproject.toml`.
- If the project distributes a community sidecar image that contains BabelDOC,
  the release notes and distribution package must include the applicable
  AGPL-3.0 notice and source-offer requirements.

Do not copy BabelDOC code into `backend/app/`, `worker/`, or `frontend/`.
