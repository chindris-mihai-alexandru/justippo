# PDF Reference Translation — Capstone Readiness

Status: Phase 8 safeguards implemented. Azure Document Intelligence is provisioned and configured
for deployment; BabelDOC remains disabled until its separately hosted sidecar is approved.

## Approved Capstone Profile

- Azure Document Intelligence tier: `F0`
- Azure resource: `evidenceeu-docintel-km-2026`
- Azure region: Italy North (`italynorth`)
- Azure endpoint: `https://evidenceeu-docintel-km-2026.cognitiveservices.azure.com`
- Azure input limit enforced by EvidenceEU: two pages and 4 MiB
- Input data: synthetic, non-personal PDF fixtures only during validation
- Output: translated reference PDF plus document requirements and verified EU-law context
- Explicitly excluded: form filling, editing, signing, submission, and preservation of interactive
  controls

The normal EvidenceEU product ceiling remains 20 pages and 10 MiB. F0 deliberately narrows that
ceiling. Moving to S0 requires a configuration and budget review, not a code change.

## Azure Activation Checklist

1. [x] Create a Document Intelligence resource in an approved European region (Italy North).
2. [x] Confirm its pricing tier is F0 and record the resource region in the deployment evidence.
3. [x] Configure the resource endpoint as a non-sensitive production Worker variable.
4. [x] Store the resource key as the GitHub Actions secret
   `AZURE_DOCUMENT_INTELLIGENCE_KEY`; CI deploys it as an encrypted Cloudflare Worker secret.
   Never place it in frontend configuration, committed `.env` files, screenshots, logs, or
   support messages.
5. [x] Configure these backend values:

   ```text
   AZURE_DOCUMENT_INTELLIGENCE_ENABLED=true
   AZURE_DOCUMENT_INTELLIGENCE_TIER=F0
   AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=https://evidenceeu-docintel-km-2026.cognitiveservices.azure.com
   AZURE_DOCUMENT_INTELLIGENCE_KEY=<GitHub Actions secret deployed to the Worker>
   ```

6. Configure an Azure budget alert even when student credit is available.
7. Run only the synthetic one-page and two-page fixtures first. Confirm that a three-page fixture
   is rejected before any Azure request.

## BabelDOC Deployment Checklist

1. Choose a container host reachable from the Cloudflare API Worker. Local Docker is sufficient
   only when the presentation uses a local backend.
2. Keep the BabelDOC container and its AGPL-3.0 source distribution separate from the MIT backend.
3. Protect `POST /translate` with service-to-service authentication at the hosting boundary, such
   as Cloudflare Access or a private service network. Do not expose it as an unauthenticated public
   endpoint.
4. Use an EU processing region where the selected host supports one.
5. Configure the Cloudflare AI Gateway endpoint, server-side token, and selected translation model.
6. Publish the sidecar source, local modifications, license, and corresponding-source notice needed
   for network use under AGPL-3.0.
7. Pre-warm the container and record processing time for both synthetic fixtures.

## Cost Controls

- F0 prevents Azure page charges within its published free allowance, subject to the Azure
  subscription's current terms and quotas.
- BabelDOC has no per-document software fee, but its container host and translation model may incur
  usage charges.
- AI Gateway does not remove the underlying model-provider cost. Set provider usage limits and
  avoid unrestricted public access.
- Record the observed Azure, hosting, and inference cost after the synthetic validation run. Do not
  claim the complete pipeline is cost-free until that evidence exists.

## Go/No-Go Evidence

- [ ] Product Owner approves the Azure and BabelDOC external-service boundary.
- [x] Azure resource uses F0 in an approved European region.
- [ ] Consent/privacy material identifies the Azure document-processing subprocessor.
- [ ] BabelDOC hosting is authenticated and region-approved.
- [ ] AGPL source and notices are available.
- [ ] One-page native PDF succeeds end to end.
- [ ] Two-page visible form PDF succeeds end to end.
- [ ] Three-page and greater-than-4-MiB fixtures fail before Azure analysis.
- [ ] No filename, document content, form value, provider payload, or credential appears in logs.
- [ ] A presentation-safe static fallback remains available.

Azure structure analysis activates when this configuration is deployed. The complete composed
translation path remains unavailable until BabelDOC hosting and the remaining go/no-go items are
approved.
