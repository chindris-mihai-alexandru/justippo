/**
 * Auto-aligned API client for EvidenceEU backend.
 * Types derived from docs/api/openapi.json (EvidenceEU API v1).
 *
 * All components call through this module — never inline fetch() with hardcoded shapes.
 */

import { API_BASE } from "@/lib/config";

const GDPR_HEADERS = { "X-GDPR-Consent": "demo" } as const;

// ─── Types ──────────────────────────────────────────────────────────────────

export interface OCRPage {
  readonly page: number;
  readonly text: string;
  readonly confidence: number | null;
}

export interface TranslatedPage {
  readonly page: number;
  readonly text: string;
}

export interface UploadResponse {
  readonly doc_id: string;
  readonly status: string;
  readonly ephemeral: boolean;
  readonly page_count: number;
  readonly pages: readonly OCRPage[];
  readonly classification: DocumentClassification;
}

export interface DocumentClassification {
  readonly document_type: string;
  readonly language_code: string;
  readonly quality_score: number;
  readonly confidence: number;
}

export interface TranslateRequest {
  readonly document_id: string;
  readonly source_language?: string;
  readonly target_language: "en" | "de" | "fr";
  readonly preserve_layout?: boolean;
  readonly pages?: readonly { page: number; text: string }[];
}

export interface TranslateResponse {
  readonly job_id: string;
  readonly status: string;
  readonly translated_pages?: readonly TranslatedPage[];
  readonly error?: string | null;
}

export interface SearchRequest {
  readonly query: string;
  readonly language?: string;
  readonly document_types?: readonly string[];
  readonly max_results?: number;
}

export interface SearchResult {
  readonly answer: string;
  readonly sources: readonly Record<string, string>[];
  readonly query_language: string;
  readonly result_languages: readonly string[];
}

export interface SearchSSEEvent {
  readonly id: string;
  readonly text: string;
  readonly type: string;
  readonly chunk_id: string;
  readonly entities: readonly string[];
  readonly rank: number;
}

export interface SearchSSEError {
  readonly message: string;
}

export interface SearchSSEDone {
  readonly done: true;
}

export interface DemoFallbackData {
  readonly fallbackMode: boolean;
  readonly upload?: UploadResponse;
  readonly translate?: TranslateResponse;
  readonly search?: readonly SearchSSEEvent[];
}

export interface HealthStatus {
  readonly status: string;
  readonly version: string;
  readonly dependencies: Record<string, string>;
}

export interface LivenessStatus {
  readonly status: string;
  readonly version: string;
  readonly sprint: number;
}

export interface PipelineStatus {
  readonly [key: string]: unknown;
}

// ─── Client Functions ───────────────────────────────────────────────────────

export async function uploadDocument(
  file: File,
  targetLang: string,
  headers?: Record<string, string>
): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("target_lang", targetLang);

  const res = await fetch(`${API_BASE}/api/v1/documents/`, {
    method: "POST",
    headers: { ...GDPR_HEADERS, ...headers },
    body: formData,
  });

  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Upload failed (${res.status}): ${body}`);
  }

  return res.json();
}

export async function getDocument(
  documentId: string,
  headers?: Record<string, string>
): Promise<UploadResponse> {
  const res = await fetch(`${API_BASE}/api/v1/documents/${documentId}`, {
    headers: { ...GDPR_HEADERS, ...headers },
  });

  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Get document failed (${res.status}): ${body}`);
  }

  return res.json();
}

export async function translateDocument(
  req: TranslateRequest,
  headers?: Record<string, string>
): Promise<TranslateResponse> {
  const res = await fetch(`${API_BASE}/api/v1/translate/`, {
    method: "POST",
    headers: {
      ...GDPR_HEADERS,
      "Content-Type": "application/json",
      ...headers,
    },
    body: JSON.stringify(req),
  });

  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Translation failed (${res.status}): ${body}`);
  }

  return res.json();
}

export async function getTranslationStatus(
  jobId: string,
  headers?: Record<string, string>
): Promise<TranslateResponse> {
  const res = await fetch(`${API_BASE}/api/v1/translate/status/${jobId}`, {
    headers: { ...GDPR_HEADERS, ...headers },
  });

  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Translation status failed (${res.status}): ${body}`);
  }

  return res.json();
}

export async function searchDocuments(
  req: SearchRequest,
  headers?: Record<string, string>
): Promise<SearchResult> {
  const res = await fetch(`${API_BASE}/api/v1/search/`, {
    method: "POST",
    headers: {
      ...GDPR_HEADERS,
      "Content-Type": "application/json",
      ...headers,
    },
    body: JSON.stringify(req),
  });

  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Search failed (${res.status}): ${body}`);
  }

  return res.json();
}

/**
 * SSE streaming search — returns an EventSource connected to the search stream.
 * Caller must attach 'result', 'done', and 'error' event listeners.
 * Callers should call `.close()` on the returned EventSource when done.
 */
export function searchStream(query: string, headers?: Record<string, string>): EventSource {
  const params = new URLSearchParams({ q: query });
  const url = `${API_BASE}/api/v1/search/stream?${params.toString()}`;

  const es = new EventSource(url);
  return es;
}

export async function checkHealth(headers?: Record<string, string>): Promise<HealthStatus> {
  const res = await fetch(`${API_BASE}/api/v1/health/`, {
    signal: AbortSignal.timeout(5000),
    headers: { ...headers },
  });

  if (!res.ok) {
    throw new Error(`Health check failed (${res.status})`);
  }

  return res.json();
}

export async function checkReadiness(headers?: Record<string, string>): Promise<HealthStatus> {
  const res = await fetch(`${API_BASE}/api/v1/health/ready`, {
    signal: AbortSignal.timeout(5000),
    headers: { ...headers },
  });

  if (!res.ok) {
    throw new Error(`Readiness check failed (${res.status})`);
  }

  return res.json();
}

export async function checkPipeline(headers?: Record<string, string>): Promise<PipelineStatus> {
  const res = await fetch(`${API_BASE}/api/v1/health/pipeline`, {
    signal: AbortSignal.timeout(5000),
    headers: { ...headers },
  });

  if (!res.ok) {
    throw new Error(`Pipeline check failed (${res.status})`);
  }

  return res.json();
}

export async function getSupportedLanguages(
  headers?: Record<string, string>
): Promise<{ readonly languages: readonly string[] }> {
  const res = await fetch(`${API_BASE}/api/v1/translate/languages`, {
    headers: { ...GDPR_HEADERS, ...headers },
  });

  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Get languages failed (${res.status}): ${body}`);
  }

  return res.json();
}
