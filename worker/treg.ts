// SPDX-License-Identifier: AGPL-3.0-or-later
/**
 * Justippo — treg integration (https://treg.to/integrate.md)
 *
 * One call site for every treg request. The backend (this Worker) already knows
 * which authenticated user a request belongs to, so the customer tag is set HERE
 * from request context — never exposed as an argument an LLM fills in. Every call
 * is metered by treg at the provider's own rate (0% markup); we record the settled
 * cost against our customer, keyed by treg's call id, and invoice from treg's ledger.
 *
 * Billing shape (do not reorder): tag every call → store call-id + cost → cap per
 * customer → invoice from usage/by-tag and reconcile attributed + unattributed == total.
 */

/** Env fields this module needs (subset of the Worker Env). */
export interface TregEnv {
  /** Org-scoped agent token (`treg org agent-new`). Secret: wrangler secret put TREG_TOKEN. */
  TREG_TOKEN?: string;
  /** Base URL; defaults to https://treg.to. */
  TREG_BASE?: string;
  /** Numeric org id for the budget / usage admin endpoints. */
  TREG_ORG_ID?: string;
  /** D1 binding for the local usage mirror (shared with the backend). */
  DB?: D1Database;
}

/** Per-request billing context. `customer` is a safe meta key, not a raw user id. */
export interface TregContext {
  customer: string;
  workspace?: string;
  feature?: string;
  /** Replays with the same key return the stored answer and charge nothing. */
  idempotencyKey?: string;
  /** Ceiling for this one call (USD). treg answers 402 route_max_cost if exceeded. */
  maxCostUsd?: number;
}

const TREG_BASE_DEFAULT = "https://treg.to";
/** treg meta values: letters, digits and `. _ - :` only, ≤128 chars, never email-like. */
const META_VALUE_RE = /^[A-Za-z0-9._:-]{1,128}$/;
const SESSION_COOKIE = "justippo_session";
/** Pre-rename cookie name; accepted until legacy sessions expire (≤1h TTL). */
const LEGACY_SESSION_COOKIE = "evidenceeu_session";

/** A value is safe to send as an X-Treg-Meta value (treg refuses anything else with 422). */
export function isValidMetaValue(value: string): boolean {
  return META_VALUE_RE.test(value) && !value.includes("@");
}

/**
 * Derive a stable, safe customer key from a Matrix user id (`@local:domain`).
 * The raw id contains `@` (forbidden, email-like), so strip it and normalise `:`
 * to `.`. Prefix `u_` so the key never reads as a hostname/email. Over-long ids
 * are truncated to stay within the 128-char meta limit.
 */
export function customerKey(matrixUserId: string): string {
  const sanitized = matrixUserId
    .toLowerCase()
    .replace(/^@/, "")
    .replace(/:/g, ".")
    .replace(/[^a-z0-9._-]/g, "-");
  const key = `u_${sanitized}`;
  return key.length > 128 ? key.slice(0, 128) : key;
}

/** Build the X-Treg-Meta header from context, validating every value before any call. */
export function buildMetaTags(ctx: TregContext): string {
  const pairs: Array<[string, string]> = [["customer", ctx.customer]];
  if (ctx.workspace) pairs.push(["workspace", ctx.workspace]);
  if (ctx.feature) pairs.push(["feature", ctx.feature]);
  for (const [key, value] of pairs) {
    if (!isValidMetaValue(value)) {
      // Fail before relaying: a malformed bag is a 422 that costs nothing, but we
      // refuse it ourselves so a bad tag never reaches the ledger unattributed.
      throw new Error(`invalid treg meta value for ${key}: ${JSON.stringify(value)}`);
    }
  }
  return pairs.map(([k, v]) => `${k}=${v}`).join(", ");
}

/**
 * Resolve the billable customer from the authenticated Matrix session. Reads the
 * opaque session cookie, looks the session up in shared D1, and rejects expired
 * sessions. Returns null when there is no valid session (caller answers 401).
 * Session *refresh* stays the backend's job; an expired session here simply means
 * "not authenticated for a metered call".
 */
export async function resolveCustomer(
  request: Request,
  env: TregEnv,
): Promise<string | null> {
  if (!env.DB) return null;
  const cookie = request.headers.get("Cookie") ?? "";
  const parts = cookie.split(";").map((c) => c.trim());
  const match =
    parts.find((c) => c.startsWith(`${SESSION_COOKIE}=`)) ??
    parts.find((c) => c.startsWith(`${LEGACY_SESSION_COOKIE}=`));
  if (!match) return null;
  const name = match.startsWith(`${SESSION_COOKIE}=`)
    ? SESSION_COOKIE
    : LEGACY_SESSION_COOKIE;
  const sessionId = decodeURIComponent(match.slice(name.length + 1));
  if (!sessionId) return null;

  const row = await env.DB.prepare(
    "SELECT matrix_user_id, expires_at FROM matrix_oauth_sessions WHERE session_id = ?",
  )
    .bind(sessionId)
    .first<{ matrix_user_id: string; expires_at: number }>();
  if (!row || !row.matrix_user_id) return null;
  const now = Math.floor(Date.now() / 1000);
  if (!Number.isFinite(row.expires_at) || row.expires_at <= now) return null;
  return customerKey(String(row.matrix_user_id));
}

/** How a treg response should be treated when surfacing it to an end user. */
export type TregErrorKind = "none" | "tag" | "team" | "provider";

/**
 * Classify a treg response. treg stamps `X-Treg-Error: 1` on its OWN refusals; a
 * non-2xx without it is the provider's error relayed verbatim. Tag-level refusals
 * (tag_blocked / tag_spend_cap_reached) carry nothing about our account and are safe
 * to surface; team-level ones (insufficient_balance / platform_daily_cap_reached /
 * funds_required) leak our balance or a top-up URL and must NOT reach the user.
 */
export async function classifyTregError(response: Response): Promise<TregErrorKind> {
  if (response.ok) return "none";
  if (response.headers.get("X-Treg-Error") !== "1") return "provider";
  let error = "";
  try {
    const body = (await response.clone().json()) as { error?: string };
    error = body?.error ?? "";
  } catch {
    error = "";
  }
  if (error === "tag_blocked" || error === "tag_spend_cap_reached") return "tag";
  return "team";
}

/**
 * The ONE place Justippo talks to treg. Sets the org token + customer meta from
 * context, caps the call if asked, mirrors the settled cost into D1 keyed by treg's
 * call id, and returns the provider response unchanged for the caller to handle.
 */
export async function tregCall(
  env: TregEnv,
  ctx: TregContext,
  endpointId: string,
  init: RequestInit = {},
  search = "",
): Promise<Response> {
  if (!env.TREG_TOKEN) {
    return new Response(JSON.stringify({ error: "treg_not_configured" }), {
      status: 503,
      headers: { "Content-Type": "application/json" },
    });
  }
  const meta = buildMetaTags(ctx); // throws on a bad tag, before any spend
  const base = (env.TREG_BASE ?? TREG_BASE_DEFAULT).replace(/\/$/, "");
  const headers = new Headers(init.headers);
  headers.set("X-Treg-Token", env.TREG_TOKEN);
  headers.set("X-Treg-Meta", meta);
  if (ctx.idempotencyKey) headers.set("Idempotency-Key", ctx.idempotencyKey);
  if (ctx.maxCostUsd !== undefined) {
    headers.set("X-Treg-Route-Max-Cost", String(ctx.maxCostUsd));
  }

  const response = await fetch(`${base}/call/${endpointId}${search}`, { ...init, headers });

  // Mirror the settled truth (X-Treg-Cost-Micro), not the catalog estimate. Absent
  // header = ran on our own key, not billed → cost 0. A replay reports 0 and puts the
  // first charge in X-Treg-Original-Cost-Micro; we record 0 for the replay (no double bill).
  const callId = response.headers.get("X-Treg-Call-Id");
  const costMicro = Number(response.headers.get("X-Treg-Cost-Micro") ?? 0);
  if (env.DB && callId) {
    const now = Math.floor(Date.now() / 1000);
    try {
      await env.DB.prepare(
        `INSERT INTO treg_usage (customer, workspace, feature, endpoint_id, treg_call_id, cost_micro, created_at)
         VALUES (?, ?, ?, ?, ?, ?, ?)
         ON CONFLICT(treg_call_id) DO NOTHING`,
      )
        .bind(
          ctx.customer,
          ctx.workspace ?? null,
          ctx.feature ?? null,
          endpointId,
          callId,
          Number.isFinite(costMicro) ? costMicro : 0,
          now,
        )
        .run();
    } catch (err) {
      // The ledger mirror is best-effort; treg's ledger is the source of truth for
      // invoices. Never fail the user's call because the mirror hiccuped.
      console.error(
        JSON.stringify({ event: "treg_usage_mirror_failed", call_id: callId, error: String(err) }),
      );
    }
  }
  return response;
}

/**
 * Admin: cap (or block) a customer's daily spend. `capMicro` null leaves the cap
 * unchanged; `status: "blocked"` cuts the customer off (caps survive the block).
 * Requires an admin token. Per-customer caps are advisory (aggregate-checked), not
 * exact — the prepaid balance is the hard limit.
 */
export async function setCustomerDailyCap(
  env: TregEnv,
  customer: string,
  opts: { capMicro?: number | null; status?: "active" | "blocked" },
): Promise<Response> {
  if (!env.TREG_TOKEN || !env.TREG_ORG_ID) {
    return new Response(JSON.stringify({ error: "treg_admin_not_configured" }), {
      status: 503,
      headers: { "Content-Type": "application/json" },
    });
  }
  if (!isValidMetaValue(customer)) {
    return new Response(JSON.stringify({ error: "invalid_customer" }), {
      status: 422,
      headers: { "Content-Type": "application/json" },
    });
  }
  const base = (env.TREG_BASE ?? TREG_BASE_DEFAULT).replace(/\/$/, "");
  const body: Record<string, unknown> = {};
  if (opts.capMicro !== undefined && opts.capMicro !== null) {
    body.daily_cap_micro = opts.capMicro;
  }
  if (opts.status) body.status = opts.status;
  return fetch(`${base}/orgs/${env.TREG_ORG_ID}/budgets/customer/${customer}`, {
    method: "PUT",
    headers: { "X-Treg-Token": env.TREG_TOKEN, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export interface UsageReconciliation {
  rows: Array<{ value: string; charged_micro: number; charged_usd: number; calls: number }>;
  attributed_micro: number;
  unattributed_micro: number;
  total_micro: number;
  /** True only when attributed + unattributed == total. Never ship an invoice otherwise. */
  balanced: boolean;
}

/**
 * Admin: read per-customer usage from treg's LEDGER (not the call log — audit rows
 * are shed under load) and assert the reconciliation invariant. `unattributed_micro`
 * is spend a call site forgot to tag; it must be reconciled to zero before invoicing.
 */
export async function reconcileCustomerUsage(
  env: TregEnv,
  days = 30,
): Promise<UsageReconciliation> {
  if (!env.TREG_TOKEN || !env.TREG_ORG_ID) {
    throw new Error("treg admin not configured (TREG_TOKEN / TREG_ORG_ID)");
  }
  const base = (env.TREG_BASE ?? TREG_BASE_DEFAULT).replace(/\/$/, "");
  const response = await fetch(
    `${base}/orgs/${env.TREG_ORG_ID}/usage/by-tag?key=customer&days=${days}`,
    { headers: { "X-Treg-Token": env.TREG_TOKEN } },
  );
  if (!response.ok) {
    throw new Error(`treg usage/by-tag failed: ${response.status}`);
  }
  const data = (await response.json()) as Omit<UsageReconciliation, "balanced">;
  const balanced =
    data.attributed_micro + data.unattributed_micro === data.total_micro;
  return { ...data, balanced };
}
