-- EvidenceEU D1 Initial Schema
-- Migration: 0001_initial_schema
-- Date: 2026-06-04
-- Sprint: 2 (document metadata + translation jobs)
--
-- Run via Cloudflare dashboard or:
--   wrangler d1 execute evidence-eu-db --file=migrations/0001_initial_schema.sql

-- ---------------------------------------------------------------------------
-- documents — ephemeral metadata per uploaded document
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS documents (
    id          TEXT PRIMARY KEY,           -- UUID (doc_id from upload response)
    filename    TEXT NOT NULL,
    mime_type   TEXT NOT NULL,
    page_count  INTEGER NOT NULL DEFAULT 0,
    detected_language TEXT NOT NULL DEFAULT '',
    status      TEXT NOT NULL DEFAULT 'processed',  -- processed | failed
    created_at  TEXT NOT NULL,              -- ISO-8601 UTC timestamp
    expires_at  TEXT                        -- optional TTL for ephemeral records
);

-- ---------------------------------------------------------------------------
-- translation_jobs — in-flight and completed translation requests
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS translation_jobs (
    job_id          TEXT PRIMARY KEY,       -- UUID
    document_id     TEXT NOT NULL,          -- references documents.id (soft FK)
    source_language TEXT NOT NULL,          -- ISO 639-1 or "auto"
    target_language TEXT NOT NULL,          -- ISO 639-1: en | de | fr
    status          TEXT NOT NULL DEFAULT 'queued',
                                            -- queued | processing | done | failed
    error           TEXT,                   -- populated on failure
    output_key      TEXT,                   -- R2 object key for translated PDF (Sprint 3)
    created_at      TEXT NOT NULL,          -- ISO-8601 UTC timestamp
    updated_at      TEXT NOT NULL           -- ISO-8601 UTC timestamp
);

-- ---------------------------------------------------------------------------
-- translation_pages — per-page translated text blocks
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS translation_pages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id      TEXT NOT NULL,              -- references translation_jobs.job_id
    page_number INTEGER NOT NULL,
    text        TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (job_id) REFERENCES translation_jobs(job_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------------
-- Indexes
-- ---------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_translation_jobs_document_id
    ON translation_jobs(document_id);

CREATE INDEX IF NOT EXISTS idx_translation_jobs_status
    ON translation_jobs(status);

CREATE INDEX IF NOT EXISTS idx_translation_pages_job_id
    ON translation_pages(job_id);
