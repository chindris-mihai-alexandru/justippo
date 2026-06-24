# BabelDOC Sidecar

Isolated HTTP wrapper for the post-capstone/community BabelDOC runtime.

The Cloudflare Python Worker backend must never import BabelDOC directly. This
sidecar owns the AGPL dependency and exposes the ADR-012 HTTP contract over
`POST /translate`.

Legal/ops references:

- `LICENSES/BABELDOC-AGPL-NOTICE.md`
- `docs/translation/babeldoc-sidecar-runbook.md`

## Local Run

```bash
docker compose --profile babeldoc up --build babeldoc
```

Health check:

```bash
curl http://localhost:8700/health
```

Run sidecar contract tests:

```bash
make test-babeldoc-sidecar
```

Equivalent Docker commands:

```bash
docker compose --profile babeldoc build babeldoc
docker run --rm evidence-eu-babeldoc python -m unittest discover -s tests -v
```

Step 1 status: `/translate` validates the request shape and returns an ADR-012
error envelope until Step 2 wires real BabelDOC execution.

## Glossary Contract

`glossary_csv_b64` is optional. When present, it must be base64-encoded UTF-8
CSV with these required columns:

```csv
term_en,term_de,term_fr
residence permit,Aufenthaltserlaubnis,titre de séjour
```

The stub validates the CSV shape now. The future execution path will write the
decoded CSV to the request temp directory and pass it to BabelDOC as a glossary
file.

## Error Contract

All `/translate` failures return the ADR-012 envelope shape:

```json
{
  "error": {
    "code": "INVALID_INPUT",
    "message": "Request payload failed validation",
    "retryable": false,
    "details": null
  }
}
```

Retryability is derived from the error code:

| Code | HTTP | Retryable |
|------|------|-----------|
| `TRANSLATION_FAILED` | 500 | false |
| `TIMEOUT` | 504 | true |
| `INVALID_INPUT` | 400 | false |
| `SERVICE_UNAVAILABLE` | 503 | true |
| `UNSUPPORTED_LANGUAGE` | 422 | false |
| `NOT_IMPLEMENTED` | 501 | false |
