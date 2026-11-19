# treg integration — per-customer usage tracking & billing

EvidenceEU calls [treg](https://treg.to) ("OpenRouter for agent tools") through **one
call site** in the edge Worker, meters every call per authenticated customer, and
invoices from treg's ledger. This implements <https://treg.to/integrate.md>; read that
first — the billing shape drives the plumbing.

## What lives where

| Piece | File | Role |
| --- | --- | --- |
| Single call site + helpers | `worker/treg.ts` | `tregCall` sets the customer tag from request context, mirrors settled cost to D1, classifies errors |
| Metered tool route | `worker/index.ts` (`/api/v1/tools/<endpoint-id>`) | resolves the customer, calls `tregCall`, surfaces only user-safe errors |
| Usage mirror | `backend/migrations/0012_treg_usage.sql` | one row per treg call id (idempotent replays never double-count) |
| Tests | `worker/treg.test.ts` | tagging, cost capture, error isolation, reconciliation invariant, session resolution |

## Customer identity

The billable customer is the authenticated Matrix user. `resolveCustomer` reads the
opaque `evidenceeu_session` cookie, looks the session up in shared D1
(`matrix_oauth_sessions`), rejects expired sessions, and derives a safe meta key with
`customerKey` (`@local:domain` → `u_local.domain`; the raw `@` is forbidden in
`X-Treg-Meta` values). No valid session → `401`. Session *refresh* stays the backend's
job; an expired session here simply means "not authenticated for a metered call".

The tag is set **in code from request context, never from a caller-supplied argument** —
a model would omit it somewhere in a long chain, and an unattributable number is worse
than no number.

## One-time setup

1. **Mint an org-scoped token** (not a personal login token — that one can demand
   `X-Treg-Org`): `treg org agent-new evidenceeu-worker`.
2. **Set Worker secrets** (per environment):
   ```sh
   wrangler secret put TREG_TOKEN --env production    # the org-scoped token
   wrangler secret put TREG_ORG_ID --env production   # numeric org id (budgets/usage)
   ```
3. **Apply the ledger migration** to the shared D1 database:
   ```sh
   wrangler d1 migrations apply evidence-eu-db --env production
   ```
4. **Turn on auto top-up** (or monitor `GET /orgs/<id>/balance`) — a flat prepaid
   balance fails every call.

## Limit what a customer spends

`setCustomerDailyCap(env, customer, { capMicro, status })` →
`PUT /orgs/<id>/budgets/customer/<customer>`. Omit the customer to set a default for
everyone. `status: "blocked"` cuts a customer off (their caps survive the block).

> Per-customer caps are **advisory**, checked against an aggregate — concurrent calls
> can overshoot by ~one call's estimate per in-flight request. The prepaid balance is
> the hard limit. Do not sell these as precise caps.

## Invoice from the ledger, not the call log

`reconcileCustomerUsage(env, days)` → `GET /orgs/<id>/usage/by-tag?key=customer&days=N`.
Audit/call-log rows are fire-and-forget and shed under load, so **anything you bill must
come from this ledger**. Before shipping an invoice:

- assert `attributed_micro + unattributed_micro == total_micro` (`balanced`);
- reconcile `unattributed_micro` to **zero** — anything left is a call site that forgot
  to tag;
- a call is credited in full to *each* tag, so `customer` and `workspace` groupings each
  reconcile to the same total on their own — never add two groupings together.

## Error handling (do not leak our account)

treg stamps `X-Treg-Error: 1` on its **own** refusals; a non-2xx without it is the
provider's error relayed verbatim. `classifyTregError` branches on that header:

- `tag` (`tag_blocked`, `tag_spend_cap_reached`) — carries nothing about our account,
  safe to forward to the user.
- `team` (`insufficient_balance`, `platform_daily_cap_reached`, `funds_required`) —
  contains our balance / a top-up URL; the route answers a generic `503` instead.
- `provider` — forward verbatim.

Failed upstream calls are not billed. Retries send `Idempotency-Key`; a replay returns
the stored answer and charges nothing (`X-Treg-Cost-Micro: 0`, original charge in
`X-Treg-Original-Cost-Micro`). The D1 mirror is best-effort and never fails the user's
call; treg's ledger remains the source of truth.

## Isolation when a tag is not enough

A tag is a label our backend asserts. If a credential ever runs on a *customer's own
machine*, mint a token pinned to them instead: `treg org agent-new cust-bot --pin
customer=<key>`. That token can only bill that customer. **Tag for counting, token for
control.**
