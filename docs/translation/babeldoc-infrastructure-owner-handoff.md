# BabelDOC Infrastructure Owner Handoff

**Goal:** Enable authenticated, layout-preserved PDF reference translation after a real EU-hosted smoke test.

## Implementation steps

1. **Provision the runtime**
   - EU region, HTTPS, minimum 2 CPU / 4 GB RAM.
   - Allow requests lasting 300 seconds.
   - Keep `POST /translate` private or bearer-token protected.

2. **Complete the service contract**
   - Sidecar: require `BABELDOC_AUTH_TOKEN` on `POST /translate`.
   - Backend adapter: send the same token as `Authorization: Bearer …`.
   - Backend adapter: include `timeout_seconds` in the request payload.
   - Use one bounded retry within the frontend's 310-second total deadline.

3. **Correct the translation model**
   - Do **not** use `@cf/meta/m2m100-1.2b`; BabelDOC requires an OpenAI-compatible chat model.
   - Configure a chat-capable model through the Cloudflare AI Gateway compatibility endpoint.
   - Verify one direct chat-completion request before testing BabelDOC.

4. **Add real readiness**
   - Keep `/health` for process liveness.
   - Add `/ready` that verifies configuration, the `babeldoc` executable, required assets, and model connectivity.
   - Do not enable production routing from `/health` alone.

5. **Deploy the container**
   - Build `sidecars/babeldoc/Dockerfile`.
   - Set:

     ```text
     BABELDOC_OPENAI_BASE_URL
     BABELDOC_OPENAI_API_KEY
     BABELDOC_OPENAI_MODEL
     BABELDOC_AUTH_TOKEN
     ```

6. **Prove the actual runtime**
   - `/ready` returns 200.
   - Translate one synthetic native German PDF to English.
   - Translate one synthetic fillable German form to English.
   - Confirm output begins with `%PDF`, layout is usable, controls are not advertised as fillable, and temporary files are deleted.
   - Record cold/warm latency and memory use.

7. **Wire production secrets**
   - Add GitHub secrets:

     ```text
     BABELDOC_SIDECAR_URL
     BABELDOC_AUTH_TOKEN
     ```

   - Update CI to inject both as Cloudflare Worker secrets.

8. **Add deployment gates**
   - Container test must invoke the real BabelDOC CLI on a synthetic PDF; mocks are insufficient.
   - Live E2E must call `/api/v1/translate/pdf-reference`.
   - Validate DE→EN, FR→EN, timeout, authentication failure, and sidecar-unavailable behavior.

9. **Enable and monitor**
   - Set `BABELDOC_ENABLED=true` only after steps 1–8 pass.
   - Deploy, run the live PDF E2E, and monitor 5xx, timeout, CPU, and memory.
   - Roll back by setting `BABELDOC_ENABLED=false`; users will continue through document-understanding translation.

## Done criteria

- Authenticated EU-hosted sidecar.
- Real DE/FR PDF translations pass.
- Total request remains below 310 seconds.
- No document content or credentials appear in logs.
- Production live E2E passes before the layout-preserved route is advertised.
