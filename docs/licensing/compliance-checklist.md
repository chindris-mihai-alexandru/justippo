# Licensing Compliance Checklist

**Date:** 2026-06-26
**Related:** [ADR-008](../adr/ADR-008-licensing-strategy.md), [ADR-012](../adr/ADR-012-babeldoc-sidecar-runtime.md)

---

## Community Path (AGPL-3.0)

### Users CAN:

- Self-host EvidenceEU for internal use (no network interaction with third parties = no AGPL trigger)
- Modify the source code for internal use
- Fork and offer as SaaS — **but must open-source all modifications** under AGPL-3.0 (Section 13)
- Use BabelDOC sidecar (AGPL-3.0, compatible with our AGPL)
- Use the frontend (MIT) without copyleft obligation
- Redistribute with original AGPL-3.0 LICENSE file intact

### Users CANNOT:

- Offer EvidenceEU as SaaS without open-sourcing modifications
- Remove or alter license headers
- Use the backend/worker under a different license without a commercial agreement
- Redistribute BabelDOC without its AGPL-3.0 notice and source-offer

---

## Commercial Path (Placeholder)

Available post-graduation for entities that cannot comply with AGPL-3.0:

| Tier | Benefits | Contact |
|------|----------|---------|
| Enterprise self-hosted | No source-sharing obligation, SSO, SLA | team@evidence-eu.eu |
| White-label/OEM | MIT frontend + commercial backend, custom branding | team@evidence-eu.eu |

See [`LICENSES/Commercial.txt`](../../LICENSES/Commercial.txt) for placeholder terms.

---

## BabelDOC Isolation (ADR-012)

BabelDOC (AGPL-3.0) runs as a separate Docker container. Communication is exclusively via HTTP POST.

- **No import:** AST test in `test_babeldoc_adapter.py` enforces no direct import
- **No propagation:** FSF guidance confirms HTTP API calls do not create derivative works
- **CI enforcement:** `license-check.yml` flags copyleft deps as warnings with documented justification

Distribution: When bundling the BabelDOC sidecar image, include the AGPL-3.0 notice (`LICENSES/BABELDOC-AGPL-NOTICE.md`) and a source-code link to the upstream repo.

---

## Contributor Guidance

### Capstone Phase (now → Jul 2026)

- **No CLA required.** DCO (Developer Certificate of Origin) via `Signed-off-by:` lines is sufficient.
- All 4 team members are co-authors with shared copyright.
- Use `git commit -s` to add the sign-off automatically.

### Post-Capstone (if external contributors arrive)

- Lightweight CLA (Apache ICLA model) will be required for dual-licensing rights.
- Required only when commercial license revenue is active.

See [`CONTRIBUTING.md`](../../CONTRIBUTING.md) for DCO instructions.

---

## DRY Note: License File Duplication

The following files contain identical license text by design (GitHub license detection requires real files, not symlinks):

- `LICENSE` = `LICENSES/AGPL-3.0-or-later.txt` (AGPL-3.0 full text)
- `frontend/LICENSE` = `LICENSES/MIT.txt` (MIT full text)

This is intentional per GitHub's [repository licensing guidelines](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository). The `LICENSES/` directory follows the [REUSE 3.0 spec](https://reuse.software/spec/) for tooling; the root/`frontend/` copies ensure GitHub's licensee detector correctly identifies each component's license.

---

## Distribution Checklist

### Docker Compose Bundle (includes BabelDOC sidecar)

- [ ] Include `LICENSE` (AGPL-3.0) at root
- [ ] Include `frontend/LICENSE` (MIT) in frontend directory
- [ ] Include `LICENSES/BABELDOC-AGPL-NOTICE.md` with sidecar
- [ ] Include `LICENSES/AGPL-3.0-or-later.txt` full AGPL text
- [ ] Provide source-code link to BabelDOC upstream: https://github.com/funstory-ai/BabelDOC
- [ ] Verify `license-check.yml` CI passes on the dependency set
- [ ] Ensure no `babeldoc` import in `backend/app/`, `worker/`, or `frontend/`

### User-Pulls Pattern (BabelDOC separately)

- [ ] Document `docker pull` command for BabelDOC sidecar image
- [ ] User is responsible for AGPL compliance on the sidecar
- [ ] EvidenceEU core distributes without BabelDOC bundled
- [ ] Our AGPL-3.0 covers only EvidenceEU code
