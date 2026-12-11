# Pivot baseline

Initial inventory observed on 2026-12-11 in the isolated Factory worktree, before the later `pivot/e2e-deps` changes. This is not a repair or production-readiness sign-off. The statement that no application code, dependencies, deployment configuration, DNS, licences, or repository visibility changed applies to that initial inventory only.

## Historical validation baseline (`pivot/validation`, 2026-12-11)

This section supersedes the "not checked" and OCR/judge statements below where they conflict. The rest of this file is kept as the original bootstrap record.

Run with isolated copies of the already-installed dependency set listed in `docs/pivot/dependency-review.md`. No lifecycle scripts, no source builds, no real-model or paid API calls.

| Check | Result |
| --- | --- |
| `make lint` + `node scripts/validate.js` | Passed |
| Backend `pytest tests/` | 2139 passed, 37 skipped, 99% branch coverage |
| Frontend Vitest | 386 passed (82 files) |
| Frontend / mobile / shared `tsc --noEmit` | Passed (after the `scrollMargin` mock and CSS module declaration fixes) |
| BabelDOC sidecar unittest | 29 passed |
| `make eval` (deterministic) | Metrics 20 passed; translation mock 31 passed (real-model 30 deselected); OCR benchmark 16 passed; eval suite 19 passed, 2 skipped |
| `make eval-judge` with no judge configured | 2 modules skipped as designed; judge wiring unit tests pass with mocked HTTP only |
| Static export, `SITE_WIP=true` and `SITE_WIP=false` | Both build. Before the fix the interactive build failed on `/privacy`, `/terms`, `/viewer` ("Couldn't find tolgee instance") |
| Playwright Chromium against the local interactive export | **38 passed, 25 failed** before the later auth/navigation fixes on `pivot/e2e-deps`. |
| PII redactor sidecar, Docker stack, real-model translation, live E2E | Not checked (no Docker daemon; quota calls not approved) |

## Validation update (`pivot/e2e-deps`, code commit `8acf6bcd`)

These local results cover the code change and were recorded before later documentation-only commits:

| Check | Result |
| --- | --- |
| `make lint` | Passed |
| Backend tests | 2,139 passed, 37 skipped, 96 warnings |
| Frontend Vitest | 388 passed |
| Chromium E2E against the local interactive export | 63 passed |
| `bun run typecheck` | Passed; the pre-push hook also passed frontend and worker typechecks |
| Storybook build and static exports with `SITE_WIP=true` and `false` | Passed |
| Frontend coverage run | All 388 tests passed, but the command exited 1 because global 80% thresholds were not met: statements/lines 76.98%, functions 62.68% |

The earlier 38-pass/25-fail E2E result is a historical baseline, not this branch's result. PR #12's GitHub checks are tracked separately; the main-branch Lighthouse snapshot below is not a PR measurement.

Corrections to the bootstrap record:

- OCR benchmark tests existed in `backend/tests/benchmark/run_ocr_benchmark.py`, which pytest does not discover by name. `test_ocr_benchmark.py` now re-exports them; they run under `make eval`.
- The judge suite now uses one shared opt-in provider (`docs/testing/judge/provider.py`). Remote calls go through `app/integrations/cloudflare/gateway.py`; the local fallback accepts only unauthenticated loopback URLs.

The original 25 Playwright failures included stale navigation labels and mock-session redirects. The fixes on `pivot/e2e-deps` were exercised by the 63-test local Chromium run above; the branch still requires its GitHub CI result.

Secret scan: the initial Gitleaks scan recorded zero findings, but a later full-tree scan produced 43 noisy findings. The changed-file and working-diff scans for `pivot/e2e-deps` reported no findings. These results are scoped to their respective scans; none proves that no secret exists.

## Git and repository size

- Default branch: `main`, based on local `refs/remotes/origin/HEAD -> refs/remotes/origin/main`. No fetch was performed; remote branch inventory can therefore be stale.
- Starting commit: `30a12e584183b1d562da20d33b705d2a8ff6751b`.
- Working branch: `pivot/bootstrap`. Bootstrap commit: `3e6407b`.
- Local branches observed: `chore/justippo-docker`, `ci/delivery-health`, `droid/bootstrap-pivot-repository`, `main`, `pivot/bootstrap`, `pr-249`. No existing branch was deleted or rewritten.
- Remote refs observed: `origin/main` and the symbolic `origin/HEAD` (displayed as `origin` by the short-ref listing).
- Before adding this baseline and the ledger: 1,336 tracked files, 87,085,293 bytes (about 83.05 MiB), measured from current file sizes with `git ls-files`.
- Shared Git object store: 238.47 MiB packed, 7.43 MiB loose; 20,165 packed objects, 582 loose objects, four packs (`git count-objects -vH`). These figures cover the shared repository, not an independent worktree clone.
- Git reported one garbage entry (64 bytes) in the shared worktree metadata. It was deliberately left alone.

## How to run each app

Commands below are an inspected runbook, **not commands successfully exercised here**. Run only after the brief's named, pinned dependency and install-script approvals. Do not use `npx` to silently download missing packages.

| Surface | Existing entry point | Prerequisites / caveats |
| --- | --- | --- |
| Full development stack | From repository root: `make dev` (`docker compose up --watch`); `make dev-build` rebuilds | Docker daemon, approved images/dependencies, private root/backend/frontend environment files, and the existing external `justippo_chromadb_data` volume. Backend port 8000, frontend 3000, Chroma 8500, Hindsight API 8601 and control-plane 9999, Propella 8700. No containers were started. |
| FastAPI backend | `cd backend && uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload` | Approved environment with the optional dependencies needed by the selected services. Docker's development entry point is documented in `backend/Dockerfile`. Requests require the existing GDPR consent headers. Do not assume a minimal dependency install is sufficient. |
| Next.js frontend | `cd frontend && bun run dev` | Script sets `NEXT_EXPORT=false`; development normally serves port 3000. `bun run build:export` builds a static export; `bun run start` runs the non-export production server. No build or browser check was run. |
| Proxy Worker | `cd worker && bun run dev` | Script runs `wrangler dev --env development`; inspect bindings in `worker/wrangler.toml` before local use. No Wrangler command was run. |
| Mobile (Expo) | `cd apps/mobile && bun run dev`; root shortcut `make dev-mobile` invokes `npx expo start --web` | `ios` / `android` scripts invoke native Expo builds; `build` exports web. Treat mobile as “Next”, not as a verified built product. No emulator, native build, or Expo service was used. |
| Shared TypeScript package | `cd packages/shared && bun run build` | Runs `tsc --noEmit`; this is a library, not a separately served app. |
| BabelDOC sidecar | After approvals, use the existing local Compose stack: `cd deploy/local && docker compose up -d`; alternatively the sidecar image starts Uvicorn on 8750 | `sidecars/babeldoc/Dockerfile` and requirements define the image. Hindsight and Synapse also have local deployment configuration. No image was built or pulled. |
| PII redactor sidecar | From root: `docker compose --profile pii-redaction up pii-redactor` | Port 8760; image installs Presidio, spaCy, and an English model. Dependency/model execution was not approved or performed. |
| Local Hindsight / supporting services | `cd deploy/hindsight-local && docker compose up -d`, or the separate `deploy/local` stack | Separate alternatives, not instructions to run both stacks simultaneously. See their READMEs for private env setup and ports. Public Tunnel setup is **not** part of this baseline. |

Sources: `Makefile`, root and workspace `package.json` files, `docker-compose.yml`, backend/frontend/sidecar Dockerfiles, `deploy/local/README.md`, `deploy/hindsight-local/README.md`.

## Current checks and every discovered suite

**No application test suite obtained a local pass/fail result.** The dependency hard stop remains in effect. “Not checked” means not executed, not passed and not a demonstrated test failure. File counts are inventory counts, not collected test counts.

Two required pre-commit commands were attempted safely before the bootstrap commit:

| Command actually attempted | Result |
| --- | --- |
| `UV_OFFLINE=1 UV_NO_SYNC=1 UV_PYTHON_DOWNLOADS=never make lint` | Exit 2: `Failed to spawn: ruff`, executable missing. Ruff formatting and frontend ESLint were not reached. uv created an ignored, dependency-empty `backend/.venv` using CPython 3.14.9; no package was installed. |
| `make test-backend` | Exit 2: Docker daemon unavailable at its configured socket. No pytest process or test ran. Compose also warned that `HINDSIGHT_LLM_API_KEY` was unset; no secret value was printed. |

| Suite / check | Existing command or direct scoped command (after approval) | Current local result |
| --- | --- | --- |
| Backend overall | `make test-backend`; or `cd backend && uv run pytest tests/ -v` | Not checked; Docker unavailable, dependency approval incomplete. 118 Python test files across the directories below. |
| Backend unit | `cd backend && uv run pytest tests/unit/ -v` | Not checked; 107 files including nested core/middleware tests. |
| Backend top-level integrations / evidence / observability | `cd backend && uv run pytest tests/test_*.py -v` | Not checked; six files. |
| Backend integration | `cd backend && uv run pytest tests/integration/ -v` | Not checked; two files (translation and real Matrix server). Real services need separate review. |
| Backend security | `cd backend && uv run pytest tests/security/ -v` | Not checked; two files. |
| Backend accessibility E2E | `cd backend && uv run pytest tests/e2e/test_accessibility.py -v` | Not checked; requires reviewed browser/service dependencies. |
| Translation accuracy, mocked | `cd backend && uv run pytest tests/integration/test_translation_accuracy.py -v -k "not RealModel"` | **All 30 cases TC-001 through TC-030: not checked.** IDs were counted directly in the YAML, not by importing its loader. |
| Translation accuracy, real model | `cd backend && TRANSLATION_INTEGRATION_TESTS=true TRANSLATION_TEST_DELAY_S=0.5 uv run pytest tests/integration/test_translation_accuracy.py -v -k RealModel` | **All 30 cases: not checked.** Class parametrizes the same YAML cases. This invokes the real gateway/model and must not be enabled without separate API/quota approval. |
| Translation service accuracy unit tests | `cd backend && uv run pytest tests/unit/test_translation_accuracy.py -v` | Not checked; part of backend unit suite, distinct from the YAML integration suite. |
| OCR benchmark | Documented command: `cd backend && uv run pytest tests/benchmark/ -k "not Live and not Reducto" -v` | Not checked. Current directory has fixture generator, runner, conftest, load-test files and query data, but **no `test_*.py` benchmark module**. The AGENTS.md historical 16-test statement is not verified against this checkout. |
| Frontend unit (Vitest) | `make test-frontend` / `cd frontend && bun run test` | Not checked; 82 test files, no installed Node dependencies. |
| Worker unit (Vitest) | `cd worker && bun run test` | Not checked; two test files, no installed Node dependencies. |
| Playwright normal E2E | `make test-e2e`; CI uses `cd frontend && npx playwright test --project=chromium` | Not checked; 15 spec files. Requires an approved local CLI, browsers, and frontend export. Default config also includes a separate local-only `live` project. |
| Playwright local live integration | `cd frontend && npx playwright test live.integration --project=live` | Not checked; real backend and seeded Hindsight required. |
| Playwright deployed live pipeline | `cd frontend && npx playwright test --config=playwright.live.config.ts` | Not checked; one live spec; requires `LIVE_FRONTEND_URL` and exercises deployed services. |
| BrowserStack cross-browser | `cd frontend && bun run test:e2e:browserstack` | Not checked; account credentials, external execution and possible billing not authorized. |
| Storybook interaction / accessibility | `cd frontend && bun run test:storybook` or `bun run test-storybook` | Not checked; requires approved runner and served/built Storybook. |
| Chromatic visual testing | Existing CI `chromatic` job | Not checked locally; external publish not requested. |
| BabelDOC contract / runtime | `cd sidecars/babeldoc && uv run python -m unittest discover -s tests -v` | Not checked locally; two unittest files; requires reviewed FastAPI/Pydantic dependencies. CI invocation pins FastAPI 0.115.6, httpx 0.28.1 and Uvicorn 0.34.0. |
| PII redactor contract | `docker compose --profile pii-redaction run --rm --no-deps pii-redactor python -m pytest tests/ -v` | Not checked; one file, daemon/dependencies/model unavailable or unapproved. |
| Multilingual RAG evaluation | `make eval-multilingual`; `make eval-seed-and-lint` also seeds | Not checked locally; HTTP/backend/Hindsight dependencies. Do not seed or invoke model services as part of this baseline. |
| LLM judge evaluation | `make eval-judge` | Not checked; two test files. Imports include `deepeval` and `evals.judge.anthropic_judge`; this checkout's judge folder does not include that adapter. Do not assume a key-free skip or working fallback from comments alone. |
| Combined deterministic / judge gate | `make eval`, `make gate` | Not checked. `make eval` invokes pytest on `docs/testing/eval/` (no discovered `test_*.py`) and root `tests/benchmark/` rather than `backend/tests/benchmark/`. Left unchanged. |
| Load/performance | `make perf-locust`, `make perf-k6`, `make perf-all` | Not checked; these send real load. No performance or accuracy gate is claimed. |
| Frontend architecture / lint / types / formatting | `cd frontend && node scripts/validate.js`; `bun run lint`; `bun run typecheck`; approved pinned Prettier check | Not checked. Validator imports TypeScript, so it is not dependency-free. |
| Backend types | `cd backend && uv run mypy app/ --ignore-missing-imports --explicit-package-bases` | Not checked; dependency approval incomplete. |
| Worker types | `cd worker && bun run type-check` | Not checked. |
| Mobile / shared types and builds | `cd apps/mobile && bun run typecheck`; `cd packages/shared && bun run build` | Not checked; neither package declares a test script. |
| Deployment smoke / domain checks | Existing `scripts/smoke.sh`, Makefile smoke/pre-deploy commands and CI domain-health job | Not executed locally; no deployment, DNS change or production traffic initiated. |

### Dependency review status

- Node dependency directories were absent when inspected. Backend had no environment or `uv.lock`; the lock is explicitly ignored. The offline lint attempt subsequently created an empty environment.
- Backend requirements use unpinned ranges for most runtime/test dependencies. Therefore no fully pinned, approved backend execution set exists yet.
- `bun.lock` supplies Node package pins. Official metadata was read for ESLint 8.57.1, Vitest 1.6.1 and `@playwright/test` 1.65.1. This was **metadata review only**, not a review of every transitive package or install-script body, and not execution approval.
- Review URLs: <https://registry.npmjs.org/eslint/8.57.1>, <https://registry.npmjs.org/vitest/1.6.1>, <https://registry.npmjs.org/@playwright%2Ftest/1.65.1>.
- No dependencies were installed, no package lifecycle scripts were run, and the global pytest executable was not used.

## CI status

Read with the already configured GitHub CLI, without triggering a workflow:

```sh
gh run list --repo Justippo/justippo --branch main --limit 10 \
  --json databaseId,name,status,conclusion,headSha,createdAt,url
gh run view 47826081300 --repo Justippo/justippo \
  --json jobs,url,conclusion,headSha
```

Latest observed main-branch run: [CI, 2026-12-07, run 47826081300](https://github.com/Justippo/justippo/actions/runs/47826081300), `completed / success`, on the starting SHA.

**A green workflow is not evidence that all tests passed:**

- Detect changes, domain health, multilingual RAG evaluation, BabelDOC sidecar and CI OK jobs: reported success.
- PII redactor job: reported success, but image pull/build and the contract-test step were **skipped**.
- Backend, frontend, normal Playwright, Chromatic, BrowserStack, deployment, deployed live E2E and Lighthouse jobs: **skipped**.
- The Lighthouse score cited in `evidence-ledger.csv` is from separate main-branch run 48875601598, not this inspected run or PR #12.
- RAG evaluation's configured informational mode means job success does not itself establish accuracy thresholds.
- No CI run was triggered for the local bootstrap commit. No CI logs were downloaded to look for secrets or infer unobserved test counts.

Workflow inventory: `.github/workflows/ci.yml`, `test-translation-accuracy.yml` (manual real-model trigger), `license-check.yml`, `understand-dashboard.yml`. Main CI has PR/push/main, manual, and Monday 03:00 UTC scheduled triggers. Several optional jobs are explicitly non-blocking. Historical AGENTS.md claims of all-green suites are not substituted for today's local results.

## Deployment targets (configuration evidence only)

| Surface | Configured target |
| --- | --- |
| Next.js static frontend | Cloudflare Pages project `justippo-frontend`; CI deploys `frontend/out` to branch `main`; configured URL `https://justippo-frontend.pages.dev`. |
| Proxy Worker | `justippo-worker`; configured URL `https://justippo-worker.mc146.workers.dev`; production service binding `BACKEND -> justippo-api`. |
| API Worker | `justippo-api`, entry point `backend/app/worker.py`; Python Workers flag; configured API origin `https://justippo-api.mc146.workers.dev`. |
| Database | Shared Cloudflare D1 binding `DB`, database name `justippo-db`. |
| Local sidecars / services | Local Docker and existing Cloudflare Tunnel configuration; backend variables reference Hindsight, BabelDOC and Synapse endpoints under `mihai.codes`. No service availability or hosting location was independently checked. |
| Custom frontend domain | Existing configuration refers to `https://justippo.tech`. Ownership, DNS, renewal pricing and serving status were not checked locally and were not changed. |
| Mobile | Expo local/native/web scripts only; no confirmed store release or verified deployed mobile target. |

Sources: the three Wrangler TOML files, `.github/workflows/ci.yml`, `deploy/local/`, `deploy/cloudflared/`. Frontend Wrangler declares `.vercel/output/static`, whereas current CI deploys `out`; this discrepancy was recorded, not fixed. Backend config already sets `cpu_ms = 30000`; free-plan compatibility and post-student-benefit costs remain **not checked**, not assumed free.

## Secrets scan: executed manual method

Neither `gitleaks` nor `trufflehog` was found on PATH. A local Python-standard-library scanner read Git data; it did not install or execute third-party scanner code, send content to a service, or print matched values.

Method:

1. Enumerate all reachable objects with `git rev-list --objects --all`.
2. Read each unique object through a single `git cat-file --batch` process; scan raw bytes of every blob, including binary blobs. Retain the object ID and Git-provided path for locations. Stop on a historical match before continuing work.
3. Scan regular tracked/unignored working-tree files from `git ls-files -z --cached --others --exclude-standard`.
4. Separately scan ignored regular files from `git ls-files -z --others --ignored --exclude-standard`; do not follow symlinks.
5. Match the following patterns. Report only scope, object ID, path, rule and 1-based line; **never the matched value**.

```text
Private key: -----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----
AWS: \b(?:AKIA|ASIA)[A-Z0-9]{16}\b
GitHub: \b(?:gh[pousr]_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{50,255})\b
Slack: \bxox[baprs]-[A-Za-z0-9-]{20,255}\b
Provider key: \bsk-(?:ant-api\d\d-|proj-)?[A-Za-z0-9_-]{32,255}\b
Assignment, case-insensitive:
(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|secret[_-]?key)
\s*[:=]\s*["']([A-Za-z0-9_+/=-]{24,255})["']
```

Known-placeholder substrings were excluded, case-insensitively: `example`, `placeholder`, `your_`, `your-`, `dummy`, `test-`, `test_`, `changeme`, `replace`. Line numbers were computed by counting preceding newline bytes.

Observed results before baseline creation:

| Scope | Scanned | Result |
| --- | --- | --- |
| Reachable history | 5,514 blobs, 256,837,480 bytes | Complete traversal, zero heuristic matches. |
| Tracked/unignored working tree | 1,337 files, 87,097,539 bytes | Zero heuristic matches. |
| Ignored working-tree files, checked subsequently | 15 regular files, 30,792 bytes | Zero heuristic matches; three interpreter symlinks deliberately not followed. Includes private contacts and the generated empty environment. |

**Limits:** this is not a clean-secrets guarantee. No entropy detection or credential-validity check; short, unusual, encoded or split credentials and excluded placeholders can be missed. Unreachable Git objects, reflogs, external symlink targets, and files outside this worktree were not scanned. Git's historical path mapping is a representative path per unique object, not every historical path. No committed secret was detected by these rules, so no rotation or history rewrite was undertaken.

## Manual follow-up checklist

These items remain **not checked** until the user approves the necessary execution:

- Review the complete pinned dependency sets and their install scripts, including transitive packages; resolve the backend's currently unpinned requirements without changing repository dependencies. Then obtain approval by name/version.
- With approved dependencies and a user-started Docker daemon, run the local suite commands above and record actual passes, failures and skips. Do not infer success from zero collection.
- Run all 30 mock cases and separately obtain API/quota approval before real-model cases. Sources: [canonical YAML](https://github.com/Justippo/justippo/blob/main/docs/testing/translation-test-cases.yaml), [translation tests](https://github.com/Justippo/justippo/blob/main/backend/tests/integration/test_translation_accuracy.py).
- Confirm the missing OCR benchmark module and judge adapter with the maintainer before deciding whether/how to restore anything. Source: [benchmark directory](https://github.com/Justippo/justippo/tree/main/backend/tests/benchmark), [judge directory](https://github.com/Justippo/justippo/tree/main/docs/testing/judge).
- Inspect CI artifacts and actual test-step outcomes, not only job conclusions: [Actions](https://github.com/Justippo/justippo/actions).
- In the user's existing Cloudflare account, verify deployments, resource plan and costs. Manual dashboard URL: <https://dash.cloudflare.com/>. Do not provision, deploy, change DNS, enter credentials into another service, or change billing.
- After named/version approval of a stronger scanner, repeat the scan locally with redaction. Read project instructions first: <https://github.com/gitleaks/gitleaks>, <https://github.com/trufflesecurity/trufflehog>. If a committed secret is found, stop and report only file/line; the user rotates it.

## Deliberately deferred in the original baseline

No pivot implementation, external legal/business claim verification, naming, domain purchase, outreach, reviewer-droid creation, fixes, or automation setup. `evidence-ledger.csv` is header-only as explicitly requested; the brief's claims remain hypotheses. This baseline records repository/configuration observations and their limitations, not new verified market or regulatory claims.
