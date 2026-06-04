-- EvidenceEU D1 Audit Log Schema
-- Migration: 0002_audit_log
-- Date: 2026-06-04
-- Sprint: 2 — GDPR Article 30 records of processing
--
-- Run via:
--   wrangler d1 execute evidence-eu-db --file=migrations/0002_audit_log.sql

CREATE TABLE IF NOT EXISTS audit_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp       TEXT NOT NULL,          -- ISO-8601 UTC (e.g. 2026-06-04T18:00:00Z)
    method          TEXT NOT NULL,          -- HTTP method: GET | POST | etc.
    path            TEXT NOT NULL,          -- URL path (no query string — GDPR)
    status_code     INTEGER NOT NULL,
    duration_ms     INTEGER,                -- wall-clock ms for the request
    request_id_hash TEXT,                   -- SHA256[:8] of a unique request nonce (no PII)
    mime_type       TEXT,                   -- Content-Type of uploaded file, if any
    target_lang     TEXT                    -- target_lang form field, if present
);

CREATE INDEX IF NOT EXISTS idx_audit_log_timestamp
    ON audit_log(timestamp);

CREATE INDEX IF NOT EXISTS idx_audit_log_path
    ON audit_log(path);
