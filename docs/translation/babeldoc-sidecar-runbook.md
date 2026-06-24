# BabelDOC Sidecar Runbook

Status: skeleton runtime only. Real layout-preserving execution remains pending
the ADR-012 / #42 licensing decision and the later Workers AI backend wiring.

## Local Commands

Build and test the sidecar contract:

```bash
make test-babeldoc-sidecar
```

Run the sidecar locally:

```bash
make babeldoc-sidecar
```

>>>>>>> origin/main
Health check:

```bash
curl http://localhost:8700/health
```

## Current Contract

`POST /translate` validates:

- supported languages: `en`, `de`, `fr`
- base64 document payload
- optional base64 UTF-8 glossary CSV
- glossary columns: `term_en`, `term_de`, `term_fr`

When validation succeeds, the skeleton returns:

```json
{
  "error": {
    "code": "NOT_IMPLEMENTED",
    "message": "BabelDOC sidecar stub — real execution not yet wired",
    "retryable": false,
    "details": null
  }
}
```

## CI

The main CI workflow includes a `BabelDOC Sidecar` job. It runs when
`sidecars/babeldoc/**`, `docker-compose.yml`, `Makefile`, or CI config changes.

The job:

1. Builds the sidecar Docker image.
2. Runs `python -m unittest discover -s tests -v` inside the image.
3. Feeds the `CI OK` gate, so sidecar contract failures block deployment.

## Runtime Notes For Future Execution

When real execution is added:

- Keep Workers AI / Cloudflare Gateway credentials out of committed env files.
- Do not add BabelDOC to `backend/pyproject.toml`.
- Write request documents and glossary CSVs to a per-request temp directory
  inside the sidecar container only.
- Return ADR-012 error envelopes for timeout, validation, service availability,
  and translation failures.
- Keep user document bytes out of logs and validation error details.
>>>>>>> origin/main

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
