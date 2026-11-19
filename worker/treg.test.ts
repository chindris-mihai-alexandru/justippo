import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import {
  customerKey,
  isValidMetaValue,
  buildMetaTags,
  resolveCustomer,
  classifyTregError,
  tregCall,
  setCustomerDailyCap,
  reconcileCustomerUsage,
  TregEnv,
} from "./treg";
import worker, { Env } from "./index";

const fetchWorker = worker.fetch as unknown as (
  request: Request,
  env: Env,
  context: ExecutionContext,
) => Promise<Response>;

const mockCtx = (): ExecutionContext =>
  ({ waitUntil: vi.fn(), passThroughOnException: vi.fn() }) as unknown as ExecutionContext;

/** A D1 mock whose prepare().bind() resolves `first`/`run` from the given handlers. */
function mockDB(opts: { first?: unknown; runError?: Error } = {}): D1Database {
  const run = opts.runError
    ? vi.fn().mockRejectedValue(opts.runError)
    : vi.fn().mockResolvedValue({ success: true });
  const first = vi.fn().mockResolvedValue(opts.first ?? null);
  const bind = vi.fn(() => ({ first, run }));
  const prepare = vi.fn(() => ({ bind }));
  return { prepare } as unknown as D1Database;
}

function tregResponse(opts: {
  status?: number;
  body?: unknown;
  costMicro?: string | null;
  callId?: string | null;
  tregError?: boolean;
}): Response {
  const headers = new Headers({ "Content-Type": "application/json" });
  if (opts.costMicro !== null && opts.costMicro !== undefined) {
    headers.set("X-Treg-Cost-Micro", opts.costMicro);
  }
  if (opts.callId !== null && opts.callId !== undefined) {
    headers.set("X-Treg-Call-Id", opts.callId);
  }
  if (opts.tregError) headers.set("X-Treg-Error", "1");
  return new Response(JSON.stringify(opts.body ?? {}), {
    status: opts.status ?? 200,
    headers,
  });
}

describe("customerKey", () => {
  it("strips @, normalises : to . and prefixes u_", () => {
    expect(customerKey("@demo_bot:evidenceeu.eu.mihai.codes")).toBe(
      "u_demo_bot.evidenceeu.eu.mihai.codes",
    );
  });
  it("lowercases and replaces forbidden characters", () => {
    expect(customerKey("@User Name:dom.com")).toBe("u_user-name.dom.com");
  });
  it("never contains @ (email-like) and stays a valid meta value", () => {
    const key = customerKey("@a:b.com");
    expect(key).not.toContain("@");
    expect(isValidMetaValue(key)).toBe(true);
  });
  it("truncates an over-long id to the 128-char meta limit", () => {
    const key = customerKey("@" + "x".repeat(300) + ":d.com");
    expect(key.length).toBeLessThanOrEqual(128);
    expect(isValidMetaValue(key)).toBe(true);
  });
});

describe("isValidMetaValue", () => {
  it("accepts letters, digits and . _ - :", () => {
    expect(isValidMetaValue("cust_8123.ws-9:feat")).toBe(true);
  });
  it("rejects @ (email-like), spaces, empty and over-long values", () => {
    expect(isValidMetaValue("a@b.com")).toBe(false);
    expect(isValidMetaValue("has space")).toBe(false);
    expect(isValidMetaValue("")).toBe(false);
    expect(isValidMetaValue("x".repeat(129))).toBe(false);
  });
});

describe("buildMetaTags", () => {
  it("tags customer alone", () => {
    expect(buildMetaTags({ customer: "u_a.b" })).toBe("customer=u_a.b");
  });
  it("adds workspace and feature when present", () => {
    expect(buildMetaTags({ customer: "u_a", workspace: "ws1", feature: "tools" })).toBe(
      "customer=u_a, workspace=ws1, feature=tools",
    );
  });
  it("throws on an invalid value before any call is made", () => {
    expect(() => buildMetaTags({ customer: "bad@value" })).toThrow(/invalid treg meta/);
    expect(() => buildMetaTags({ customer: "u_a", workspace: "bad space" })).toThrow(
      /workspace/,
    );
  });
});

describe("resolveCustomer", () => {
  const req = (cookie?: string) =>
    new Request("http://localhost/api/v1/tools/x", {
      headers: cookie ? { Cookie: cookie } : {},
    });

  it("returns null without a DB binding", async () => {
    expect(await resolveCustomer(req("justippo_session=s1"), {})).toBeNull();
  });
  it("returns null without the session cookie", async () => {
    expect(await resolveCustomer(req(), { DB: mockDB() })).toBeNull();
  });
  it("returns null when the cookie value is empty", async () => {
    expect(await resolveCustomer(req("justippo_session="), { DB: mockDB() })).toBeNull();
  });
  it("returns null for an unknown session", async () => {
    const env = { DB: mockDB({ first: null }) };
    expect(await resolveCustomer(req("justippo_session=s1"), env)).toBeNull();
  });
  it("returns null for an expired session", async () => {
    const env = {
      DB: mockDB({ first: { matrix_user_id: "@u:d.com", expires_at: 1 } }),
    };
    expect(await resolveCustomer(req("justippo_session=s1"), env)).toBeNull();
  });
  it("returns null for a corrupt expires_at", async () => {
    const env = {
      DB: mockDB({ first: { matrix_user_id: "@u:d.com", expires_at: "soon" } }),
    };
    expect(await resolveCustomer(req("justippo_session=s1"), env)).toBeNull();
  });
  it("returns the customer key for a valid session", async () => {
    const future = Math.floor(Date.now() / 1000) + 3600;
    const env = {
      DB: mockDB({ first: { matrix_user_id: "@u:d.com", expires_at: future } }),
    };
    expect(await resolveCustomer(req("justippo_session=s1"), env)).toBe("u_u.d.com");
  });
  it("accepts the legacy pre-rename cookie during the transition", async () => {
    const future = Math.floor(Date.now() / 1000) + 3600;
    const env = {
      DB: mockDB({ first: { matrix_user_id: "@u:d.com", expires_at: future } }),
    };
    expect(await resolveCustomer(req("evidenceeu_session=s1"), env)).toBe("u_u.d.com");
  });
  it("prefers the current cookie when both names are present", async () => {
    const future = Math.floor(Date.now() / 1000) + 3600;
    const env = {
      DB: mockDB({ first: { matrix_user_id: "@u:d.com", expires_at: future } }),
    };
    const r = req("evidenceeu_session=old; justippo_session=new");
    expect(await resolveCustomer(r, env)).toBe("u_u.d.com");
  });
  it("ignores unrelated cookies and finds the session among several", async () => {
    const future = Math.floor(Date.now() / 1000) + 3600;
    const env = {
      DB: mockDB({ first: { matrix_user_id: "@u:d.com", expires_at: future } }),
    };
    const r = req("other=1; justippo_session=s1; another=2");
    expect(await resolveCustomer(r, env)).toBe("u_u.d.com");
  });
});

describe("classifyTregError", () => {
  it("returns none for a successful response", async () => {
    expect(await classifyTregError(tregResponse({ status: 200 }))).toBe("none");
  });
  it("returns provider for a non-2xx without X-Treg-Error", async () => {
    expect(await classifyTregError(tregResponse({ status: 404, body: { error: "x" } }))).toBe(
      "provider",
    );
  });
  it("returns tag for tag_blocked and tag_spend_cap_reached", async () => {
    expect(
      await classifyTregError(tregResponse({ status: 403, tregError: true, body: { error: "tag_blocked" } })),
    ).toBe("tag");
    expect(
      await classifyTregError(
        tregResponse({ status: 429, tregError: true, body: { error: "tag_spend_cap_reached" } }),
      ),
    ).toBe("tag");
  });
  it("returns team for balance / platform refusals (must not leak)", async () => {
    expect(
      await classifyTregError(
        tregResponse({ status: 402, tregError: true, body: { error: "insufficient_balance" } }),
      ),
    ).toBe("team");
  });
  it("returns team when a treg refusal body is not JSON", async () => {
    const r = new Response("not json", { status: 402, headers: { "X-Treg-Error": "1" } });
    expect(await classifyTregError(r)).toBe("team");
  });
});

describe("tregCall", () => {
  beforeEach(() => vi.stubGlobal("fetch", vi.fn()));
  afterEach(() => vi.unstubAllGlobals());

  it("returns 503 when no token is configured", async () => {
    const r = await tregCall({}, { customer: "u_a" }, "ep");
    expect(r.status).toBe(503);
  });

  it("sets token, customer meta, idempotency and cost ceiling headers", async () => {
    const fetchMock = vi.fn().mockResolvedValue(tregResponse({ callId: "c1", costMicro: "123" }));
    vi.stubGlobal("fetch", fetchMock);
    await tregCall(
      { TREG_TOKEN: "tok" },
      { customer: "u_a", workspace: "ws1", idempotencyKey: "idem-1", maxCostUsd: 0.05 },
      "treg.people.email.find",
      { method: "POST" },
    );
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("https://treg.to/call/treg.people.email.find");
    const h = init.headers as Headers;
    expect(h.get("X-Treg-Token")).toBe("tok");
    expect(h.get("X-Treg-Meta")).toBe("customer=u_a, workspace=ws1");
    expect(h.get("Idempotency-Key")).toBe("idem-1");
    expect(h.get("X-Treg-Route-Max-Cost")).toBe("0.05");
  });

  it("forwards the query string and uses a custom base", async () => {
    const fetchMock = vi.fn().mockResolvedValue(tregResponse({}));
    vi.stubGlobal("fetch", fetchMock);
    await tregCall({ TREG_TOKEN: "t", TREG_BASE: "https://x.test/" }, { customer: "u_a" }, "ep", {}, "?q=1");
    expect(fetchMock.mock.calls[0][0]).toBe("https://x.test/call/ep?q=1");
  });

  it("mirrors the settled cost and call id into the ledger", async () => {
    const db = mockDB();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(tregResponse({ callId: "c9", costMicro: "4950" })));
    await tregCall({ TREG_TOKEN: "t", DB: db }, { customer: "u_a", feature: "tools" }, "ep");
    const bind = (db.prepare as ReturnType<typeof vi.fn>).mock.results[0].value.bind;
    const args = bind.mock.calls[0];
    expect(args[0]).toBe("u_a"); // customer
    expect(args[4]).toBe("c9"); // treg_call_id
    expect(args[5]).toBe(4950); // cost_micro
  });

  it("records cost 0 when the cost header is absent (own key, not billed)", async () => {
    const db = mockDB();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(tregResponse({ callId: "c0", costMicro: null })));
    await tregCall({ TREG_TOKEN: "t", DB: db }, { customer: "u_a" }, "ep");
    const bind = (db.prepare as ReturnType<typeof vi.fn>).mock.results[0].value.bind;
    expect(bind.mock.calls[0][5]).toBe(0);
  });

  it("does not write the ledger when there is no call id", async () => {
    const db = mockDB();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(tregResponse({ callId: null })));
    await tregCall({ TREG_TOKEN: "t", DB: db }, { customer: "u_a" }, "ep");
    expect(db.prepare).not.toHaveBeenCalled();
  });

  it("throws on an invalid customer tag before spending", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    await expect(tregCall({ TREG_TOKEN: "t" }, { customer: "bad@x" }, "ep")).rejects.toThrow(
      /invalid treg meta/,
    );
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("still returns the response when the ledger mirror fails", async () => {
    const db = mockDB({ runError: new Error("d1 down") });
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(tregResponse({ callId: "c1", costMicro: "10" })));
    const r = await tregCall({ TREG_TOKEN: "t", DB: db }, { customer: "u_a" }, "ep");
    expect(r.status).toBe(200);
  });
});

describe("setCustomerDailyCap", () => {
  beforeEach(() => vi.stubGlobal("fetch", vi.fn()));
  afterEach(() => vi.unstubAllGlobals());

  it("returns 503 when admin env is missing", async () => {
    const r = await setCustomerDailyCap({}, "u_a", { capMicro: 100 });
    expect(r.status).toBe(503);
  });
  it("returns 422 for an invalid customer key", async () => {
    const r = await setCustomerDailyCap({ TREG_TOKEN: "t", TREG_ORG_ID: "1" }, "bad@x", { capMicro: 1 });
    expect(r.status).toBe(422);
  });
  it("PUTs the cap and status to the budgets endpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response("{}", { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    await setCustomerDailyCap({ TREG_TOKEN: "t", TREG_ORG_ID: "7" }, "u_a", {
      capMicro: 5000000,
      status: "blocked",
    });
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("https://treg.to/orgs/7/budgets/customer/u_a");
    expect(init.method).toBe("PUT");
    expect(JSON.parse(init.body)).toEqual({ daily_cap_micro: 5000000, status: "blocked" });
  });
});

describe("reconcileCustomerUsage", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("throws when admin env is missing", async () => {
    await expect(reconcileCustomerUsage({})).rejects.toThrow(/not configured/);
  });
  it("throws on a non-ok ledger response", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("{}", { status: 500 })));
    await expect(reconcileCustomerUsage({ TREG_TOKEN: "t", TREG_ORG_ID: "1" })).rejects.toThrow(
      /failed: 500/,
    );
  });
  it("reports balanced when attributed + unattributed == total", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({ rows: [], attributed_micro: 41234, unattributed_micro: 1880, total_micro: 43114 }),
          { status: 200 },
        ),
      ),
    );
    const r = await reconcileCustomerUsage({ TREG_TOKEN: "t", TREG_ORG_ID: "1" });
    expect(r.balanced).toBe(true);
  });
  it("reports unbalanced when the invariant fails (do not invoice)", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({ rows: [], attributed_micro: 1, unattributed_micro: 1, total_micro: 999 }),
          { status: 200 },
        ),
      ),
    );
    const r = await reconcileCustomerUsage({ TREG_TOKEN: "t", TREG_ORG_ID: "1" });
    expect(r.balanced).toBe(false);
  });
});

describe("Worker /api/v1/tools route", () => {
  const future = Math.floor(Date.now() / 1000) + 3600;
  const authedEnv = (overrides: Partial<Env> = {}): Env =>
    ({
      FASTAPI_ORIGIN: "https://mock-backend.test",
      TREG_TOKEN: "tok",
      DB: mockDB({ first: { matrix_user_id: "@u:d.com", expires_at: future } }),
      ...overrides,
    }) as Env;
  const authedReq = (path: string, init?: RequestInit) =>
    new Request(`http://localhost${path}`, {
      ...init,
      headers: { Cookie: "justippo_session=s1", ...(init?.headers ?? {}) },
    });

  afterEach(() => vi.unstubAllGlobals());

  it("rejects an empty or traversal endpoint with 400", async () => {
    const r = await fetchWorker(authedReq("/api/v1/tools/"), authedEnv(), mockCtx());
    expect(r.status).toBe(400);
    const r2 = await fetchWorker(authedReq("/api/v1/tools/a..b"), authedEnv(), mockCtx());
    expect(r2.status).toBe(400);
  });

  it("returns 401 without a valid session", async () => {
    const r = await fetchWorker(
      new Request("http://localhost/api/v1/tools/ep"),
      authedEnv(),
      mockCtx(),
    );
    expect(r.status).toBe(401);
  });

  it("forwards a provider response with CORS for an authed customer", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(tregResponse({ callId: "c1", costMicro: "10", body: { ok: true } })));
    const r = await fetchWorker(authedReq("/api/v1/tools/ep"), authedEnv(), mockCtx());
    expect(r.status).toBe(200);
    expect(r.headers.get("Access-Control-Allow-Origin")).toBeTruthy();
    expect(await r.json()).toEqual({ ok: true });
  });

  it("sanitizes a team-level treg refusal to 503 (no balance leak)", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        tregResponse({ status: 402, tregError: true, callId: "c1", body: { error: "insufficient_balance", topup: "https://secret" } }),
      ),
    );
    const r = await fetchWorker(authedReq("/api/v1/tools/ep"), authedEnv(), mockCtx());
    expect(r.status).toBe(503);
    const body = await r.json();
    expect(body).toEqual({ error: "tool_temporarily_unavailable" });
    expect(JSON.stringify(body)).not.toContain("secret");
  });

  it("forwards a tag-level refusal verbatim (safe to surface)", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        tregResponse({ status: 429, tregError: true, callId: "c1", body: { error: "tag_spend_cap_reached", cap_micro: 100 } }),
      ),
    );
    const r = await fetchWorker(authedReq("/api/v1/tools/ep"), authedEnv(), mockCtx());
    expect(r.status).toBe(429);
    expect((await r.json()).error).toBe("tag_spend_cap_reached");
  });
});
