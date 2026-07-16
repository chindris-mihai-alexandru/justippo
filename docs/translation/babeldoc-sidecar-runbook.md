# BabelDOC Sidecar Runbook

Status: runtime wired behind the isolated ADR-012 HTTP boundary. Live use still
requires Cloudflare AI Gateway credentials and a deployed sidecar runtime.

## Local Commands

Build and test the sidecar contract:

```bash
make test-babeldoc-sidecar
```

Run the sidecar locally:

```bash
make babeldoc-sidecar
```

Health check:

```bash
curl http://localhost:8750/health
```

## Current Contract

`POST /translate` validates:

- supported languages: `en`, `de`, `fr`
- base64 document payload
- optional base64 UTF-8 glossary CSV
- glossary columns: `term_en`, `term_de`, `term_fr`

When validation and BabelDOC execution succeed, the sidecar returns:

```json
{
  "translated_b64": "<base64 PDF>",
  "detected_lang": "en",
  "processing_time_ms": 45230,
  "layout_preserved": true,
  "pages_processed": 5,
  "warnings": []
}
```

Required server-side configuration:

```bash
export BABELDOC_OPENAI_BASE_URL="<Cloudflare AI Gateway /compat endpoint>"
export BABELDOC_OPENAI_API_KEY="<gateway token>"
export BABELDOC_OPENAI_MODEL="<OpenAI-compatible model>"
```

Do not put real values in `.env.example`, Docker Compose, source code, logs, or
support messages.

## CI

The main CI workflow includes a `BabelDOC Sidecar` job. It runs when
`sidecars/babeldoc/**`, `docker-compose.yml`, `Makefile`, or CI config changes.

The job:

1. Builds the sidecar Docker image.
2. Runs `python -m unittest discover -s tests -v` inside the image.
3. Reports its result as a non-blocking specialized job while the self-hosted
   runner remains without a guaranteed Docker daemon.

## Runtime Safety

- Keep Workers AI / Cloudflare Gateway credentials out of committed env files.
- Do not add BabelDOC to `backend/pyproject.toml`.
- Write request documents and glossary CSVs to a per-request temp directory
  inside the sidecar container only.
- Store the gateway key in the mode `0600` temporary BabelDOC config; never add
  it to subprocess arguments.
- Return ADR-012 error envelopes for timeout, validation, service availability,
  and translation failures.
- Keep user document bytes out of logs and validation error details.
- Preserve the 10 MiB and 300-second sidecar limits. The composed orchestrator
  must enforce the 20-page product limit before invoking the renderer.

## Troubleshooting

If `/health` fails:

- Confirm the profile is enabled: `docker compose --profile babeldoc ps`.
- Check logs: `docker compose --profile babeldoc logs babeldoc`.
- Rebuild after dependency changes: `docker compose --profile babeldoc build babeldoc`.

If contract tests fail:

- Run `make test-babeldoc-sidecar`.
- Confirm `sidecars/babeldoc/tests/test_contract.py` still matches the ADR-012
  envelope.
- Confirm `sidecars/babeldoc/app/main.py` does not echo request body content in
  error details.

If `/translate` returns `SERVICE_UNAVAILABLE`:

- confirm all three `BABELDOC_OPENAI_*` variables are present;
- confirm the base URL host is exactly `gateway.ai.cloudflare.com` over HTTPS;
- confirm `babeldoc --help` succeeds inside the container.
