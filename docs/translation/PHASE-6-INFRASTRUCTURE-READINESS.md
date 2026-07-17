# Phase 6 Implementation Summary

**Date:** 2026-07-17  
**Status:** Complete  
**Deliverables:** 3 files ready for infrastructure team

---

## What's New

The backend team has completed all code-side work for the PDF reference translation feature. Infrastructure now has three resources to enable production deployment.

### 1. **Deployment Runbook**
**File:** [docs/translation/babeldoc-production-deployment.md](docs/translation/babeldoc-production-deployment.md)

A comprehensive step-by-step guide for the infrastructure owner covering:
- Pre-deployment checklist
- 10-step deployment procedure (build, test, deploy, verify)
- Operational concerns (memory, CPU, disk, cost, logging)
- Troubleshooting and rollback
- Monitoring recommendations

**Key decision points:**
- Approved EU-region host (AWS, Azure, GCP)
- Docker vs. Kubernetes deployment path
- Optional service-to-service auth token

**Audience:** Infrastructure owner, cloud platform team

---

### 2. **Docker Compose Configuration**
**File:** [docker-compose.babeldoc.yml](docker-compose.babeldoc.yml)

A production-ready Docker Compose file for standalone or integrated sidecar deployment.

**Features:**
- Resource limits (2 CPU, 4 GB RAM)
- Health checks
- Auto-restart policy
- Logging configuration
- Volume for model cache persistence
- Environment variables with sensible defaults

**Usage:**
```bash
# Standalone
docker compose -f docker-compose.babeldoc.yml up -d

# Integrated with full stack
docker compose -f docker-compose.yml -f docker-compose.babeldoc.yml up -d
```

**Audience:** DevOps engineer, platform team

---

### 3. **Validation Script**
**File:** [scripts/validate-babeldoc-sidecar.sh](scripts/validate-babeldoc-sidecar.sh)

An automated pre-deployment validation script that checks:
1. Network connectivity (can reach the sidecar)
2. Health endpoint (returns 200 with `status: ok`)
3. API contract compliance (accepts POST /translate)
4. Authentication (if token is configured)
5. Performance (latency < 1s for health check)

**Usage:**
```bash
# Test local sidecar
./scripts/validate-babeldoc-sidecar.sh http://localhost:8750

# Test production sidecar with auth
./scripts/validate-babeldoc-sidecar.sh https://babeldoc.example.com \
  --auth-token mytoken

# Verbose output for debugging
./scripts/validate-babeldoc-sidecar.sh https://babeldoc.example.com -v
```

**Exit codes:**
- `0` — All checks passed
- `1` — One or more checks failed

**Audience:** DevOps, QA, infrastructure team

---

## Next Steps for Infrastructure Team

1. **Review** [docs/translation/babeldoc-production-deployment.md](docs/translation/babeldoc-production-deployment.md) sections 1–4 (pre-deployment checklist, env setup)

2. **Test locally** (optional but recommended):
   ```bash
   docker compose -f docker-compose.babeldoc.yml up -d
   ./scripts/validate-babeldoc-sidecar.sh http://localhost:8750
   docker compose -f docker-compose.babeldoc.yml down
   ```

3. **Provision EU-region host** with required specs (4 GB RAM, 2+ cores, 1 GB disk)

4. **Deploy sidecar** following steps 5–7 in the runbook

5. **Set GitHub Actions secret:**
   ```bash
   gh secret set BABELDOC_SIDECAR_URL --body "https://{your-sidecar-url}"
   ```

6. **Validate end-to-end** (step 10 in runbook, or via the web app)

---

## Backend Status (for reference)

✅ All backend work complete:
- BabelDOC wiring is feature-gated off in `backend/wrangler.toml` until the sidecar is healthy
- CI injects `BABELDOC_SIDECAR_URL` when configured without blocking unrelated deployments
- All 23 unit tests pass (no regressions)
- Production-wiring test confirms sidecar integration
- Lint passes

The backend is **ready now**. No further code changes needed.

---

## Blocking Dependencies

**Nothing blocks deployment at this point.** Infrastructure can proceed independently:

1. ✅ Backend wiring done and safely feature-gated
2. ⏳ Sidecar deployment (external)
3. ⏳ GitHub Actions secret set (external)
4. ⏳ End-to-end validation (external)

Once steps 2–4 are complete, the next production deploy will automatically wire the sidecar and enable the full feature.

---

## Questions or Issues?

Refer to:
- **Architecture:** [docs/adr/ADR-012-babeldoc-sidecar-runtime.md](docs/adr/ADR-012-babeldoc-sidecar-runtime.md)
- **API Contract:** [docs/translation/pdf-reference-translation-api-contract.md](docs/translation/pdf-reference-translation-api-contract.md)
- **Local Testing:** [sidecars/babeldoc/README.md](sidecars/babeldoc/README.md)
- **Handoff Notes:** [docs/translation/pdf-reference-live-error-handoff.md](docs/translation/pdf-reference-live-error-handoff.md)
