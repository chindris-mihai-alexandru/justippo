# Translation Accuracy CI Setup

## Gated Real-Model Tests Workflow

The workflow `.github/workflows/test-translation-accuracy.yml` runs translation accuracy tests against the live m2m100 model via Cloudflare Workers AI.

### Requirements

1. **GitHub Secret: `CF_WORKERS_AI_API_TOKEN`**
   - Store your Cloudflare Workers AI API token in GitHub repo settings
   - Location: Settings → Secrets and variables → Actions → New repository secret
   - Name: `CF_WORKERS_AI_API_TOKEN`
   - Value: Your Cloudflare API token with Workers AI access

2. **Trigger**
   - Runs automatically on `main` branch push if files change (see `paths:` filter)
   - Or run manually via: Actions → Translation Accuracy → Run workflow

### What It Tests

- 26 parametrized test cases covering:
  - Legal terminology (EN/DE/FR)
  - Administrative documents
  - Table formatting
  - Compound words
  - False friends (aktuell/actually, etc.)
  - Multi-page consistency
  - Glossary enforcement
  
### Expected Results

- **Mock tests** (always run): 24/24 passing
- **Real-model tests** (gated by `TRANSLATION_INTEGRATION_TESTS=true`):
  - Pass if token is configured and CF gateway is available
  - Skip gracefully if token is missing (prints warning)

### Local Testing

To run real-model tests locally:

```bash
# From repo root
export CF_WORKERS_AI_API_TOKEN="your_token_here"
export TRANSLATION_INTEGRATION_TESTS=true
export TRANSLATION_TEST_DELAY_S=0.5

# Run tests
PYTEST_ADDOPTS='' uv run pytest -o addopts='' \
  backend/tests/integration/test_translation_accuracy.py -k RealModel -v
```

### Troubleshooting

**Tests skip with "gated tests skipped" message**
- Solution: Add `CF_WORKERS_AI_API_TOKEN` secret to GitHub repo

**Tests fail with "Illegal header value b'Bearer '"**
- The token is empty/malformed
- Verify token format and validity in Cloudflare dashboard

**Tests timeout**
- m2m100 requests can take 5-30s per test case
- Increase `timeout-minutes` in workflow if needed
- Rate-limiting delay is set via `TRANSLATION_TEST_DELAY_S` env var

### Test Results

Results are logged to the GitHub Actions job output and artifact (if configured).

View results:
1. Go to Actions tab in GitHub
2. Click "Translation Accuracy — Real Model Tests"
3. View logs or download artifact
