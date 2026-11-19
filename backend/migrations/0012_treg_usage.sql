-- 0012: treg per-customer usage mirror (https://treg.to/integrate.md)
-- Local mirror of metered treg calls, keyed by treg's call id. treg's own ledger
-- (GET /orgs/<id>/usage/by-tag) is the source of truth for invoices; this table is
-- for fast per-customer dashboards and reconciliation against that ledger.
CREATE TABLE IF NOT EXISTS treg_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer TEXT NOT NULL,
    workspace TEXT,
    feature TEXT,
    endpoint_id TEXT NOT NULL,
    treg_call_id TEXT NOT NULL,
    cost_micro INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL
);

-- One row per treg call id: an idempotent replay must not double-count spend.
CREATE UNIQUE INDEX IF NOT EXISTS idx_treg_usage_call_id ON treg_usage(treg_call_id);
-- Per-customer time-range queries (dashboards, local reconciliation).
CREATE INDEX IF NOT EXISTS idx_treg_usage_customer_time ON treg_usage(customer, created_at);
