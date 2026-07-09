/**
 * Hand-typed API client for EvidenceEU backend.
 * OpenAPI spec unavailable (404 on /openapi.json) — typed manually from
 * docs/demo/api-contracts.md shapes.
 *
 * All components call through this module — never inline fetch() with hardcoded shapes.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "https://evidence-eu-worker.mc146.workers.dev";

const GDPR_HEADER = { "X-GDPR-Consent": "demo" };

// ─── Types ──────────────────────────────────────────────────────────────────

export interface UploadResponse {
  readonly document_id: string;
  readonly filename: string;
  readonly page_count: number;
  readonly pages: readonly PageOCR[];
  readonly classification: {
    readonly document_type: string;
    readonly language_code: string;
    readonly quality_score: number;
    readonly confidence: number;
  };
}

export interface PageOCR {
  readonly page: number;
  readonly text: string;
  readonly confidence: number | null;
}

export interface TranslateRequest {
  readonly document_id: string;
  readonly source_language: string;
  readonly target_language: string;
  readonly preserve_layout: boolean;
  readonly pages: readonly { page: number; text: string }[];
}

export interface TranslateResponse {
  readonly job_id: string;
  readonly status: "queued" | "processing" | "done" | "failed";
  readonly translated_pages?: readonly { page: number; text: string }[];
  readonly error?: string;
}

export interface HealthResponse {
  readonly status: string;
  readonly version?: string;
}

// ─── Client Functions ───────────────────────────────────────────────────────

export async function uploadDocument(file: File, targetLang: string): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("target_lang", targetLang);

  const res = await fetch(`${API_BASE}/api/v1/documents/`, {
    method: "POST",
    headers: GDPR_HEADER,
    body: formData,
  });

  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Upload failed (${res.status}): ${body}`);
  }

  return res.json();
}

export async function translateDocument(req: TranslateRequest): Promise<TranslateResponse> {
  const res = await fetch(`${API_BASE}/api/v1/translate/`, {
    method: "POST",
    headers: {
      ...GDPR_HEADER,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(req),
  });

  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Translation failed (${res.status}): ${body}`);
  }

  return res.json();
}

export async function checkHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/api/v1/health/`, {
    signal: AbortSignal.timeout(5000),
  });

  if (!res.ok) {
    throw new Error(`Health check failed (${res.status})`);
  }

  return res.json();
}
