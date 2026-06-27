# EvidenceEU — Submission Artifact Manifest

**Version:** v1.0.0
**Date:** 2026-06-27
**Status:** ⏳ Pending demo video upload — all other artifacts ready

---

## Required Submission Links (Quantic Handbook §Deliverables)

### 1. GitHub Repository

- **URL:** https://github.com/chindris-mihai-alexandru/evidence-eu
- **Visibility:** Private
- **Grader access:** `quantic-grader` ✅ (collaborator with read permission)
- **Verify:** `gh api repos/chindris-mihai-alexandru/evidence-eu/collaborators --jq '.[].login'`

### 2. Deployed Application

| Surface                     | URL                                                      | Status  |
| --------------------------- | -------------------------------------------------------- | ------- |
| Frontend (Cloudflare Pages) | https://evidence-eu-frontend.pages.dev                   | ✅ Live |
| API Worker                  | https://evidence-eu-api.mc146.workers.dev                | ✅ Live |
| Proxy Worker                | https://evidence-eu-worker.mc146.workers.dev             | ✅ Live |
| Health check                | https://evidence-eu-api.mc146.workers.dev/api/v1/health/ | ✅ Live |

### 3. Agile Task Board

- **Notion (public — no account required):** https://interesting-crawdad-5e0.notion.site/38cbf1cf330681b484d0c68d7fc9505c?v=38cbf1cf3306818685b7000cab2cbd53&pvs=74
- **ClickUp (team working board):** https://app.clickup.com/90121672895/v/s/90127249325
- **GitHub Issues:** https://github.com/chindris-mihai-alexandru/evidence-eu/issues?q=is%3Aissue+is%3Aclosed

### 4. Design & Testing Document

- **Path in repo:** [`docs/design-and-testing.md`](../design-and-testing.md)
- **Version:** 3.0 (Sprint 3 final, 2026-06-27)
- **Sections:** 11 sections — sprint narrative, architecture, ADRs, testing strategy, GDPR, observability, AI safety, limitations, traceability matrix

### 5. Demo Video Recording

- **URL:** _(paste YouTube/Google Drive link after recording — see [`docs/demo/submission-checklist.md`](demo/submission-checklist.md))_
- **Duration:** 15–20 minutes
- **Status:** ⏳ Pending — recording plan at [`docs/demo/recording-plan.md`](demo/recording-plan.md)

---

## Additional Evidence

### GitHub Release

- **Tag:** v1.0.0
- **URL:** https://github.com/chindris-mihai-alexandru/evidence-eu/releases/tag/v1.0.0

### SRS

- **Path:** [`docs/requirements.md`](../requirements.md)
- **SRS tag:** `v1.4-srs`
- **Tag URL:** https://github.com/chindris-mihai-alexandru/evidence-eu/tree/v1.4-srs

### CI/CD Pipeline

- **Badge:** [![CI](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/workflows/ci.yml/badge.svg)](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/workflows/ci.yml)
- **Status:** ✅ All jobs passing

### Test Evidence

| Suite                            | Count                                    | Coverage |
| -------------------------------- | ---------------------------------------- | -------- |
| Backend (pytest)                 | 460 passed, 37 skipped                   | 92%      |
| Security tests                   | 33 passed (28 hardening + 5 adversarial) | —        |
| Log sanitizer + input validation | 25 passed                                | —        |
| Frontend (Vitest)                | 43 passed                                | —        |
| Playwright E2E                   | 23 tests (5 specs)                       | —        |

### Security & Compliance

| Document               | Path                                                                               |
| ---------------------- | ---------------------------------------------------------------------------------- |
| GDPR Compliance Report | [`docs/security/gdpr-compliance-report.md`](../security/gdpr-compliance-report.md) |
| AI Safety Posture      | [`docs/testing/ai-safety-posture.md`](../testing/ai-safety-posture.md)             |
| Licensing Compliance   | [`docs/licensing/compliance-checklist.md`](../licensing/compliance-checklist.md)   |

---

## Release Tag Commands (copy-paste ready)

```bash
# Tag already pushed: v1.0.0
git tag -a v1.0.0 -m "v1.0.0 — EvidenceEU Sprint 3 final capstone"
git push origin v1.0.0

# Create GitHub Release
gh release create v1.0.0 \
  --title "EvidenceEU v1.0.0 — Capstone Final" \
  --notes "See docs/submission/manifest.md for full submission artifacts." \
  --latest \
  docs/design-and-testing.md
```

## Branch Protection (post-freeze)

```bash
# Via GitHub UI: Settings → Branches → Add rule
# Branch name pattern: main
# ✅ Require a pull request before merging
# ✅ Require status checks to pass before merging: "CI OK"
# ✅ Do not allow bypassing the above settings
```

## Grader Access (already configured)

```bash
# Verify access:
gh api repos/chindris-mihai-alexandru/evidence-eu/collaborators --jq '.[].login'

# Add grader (idempotent):
gh api repos/chindris-mihai-alexandru/evidence-eu/collaborators/quantic-grader \
  -X PUT -f permission=read
```

---

_Last updated 2026-06-27 by Mihai Chindriș_
