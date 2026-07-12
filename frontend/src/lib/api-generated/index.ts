/**
 * Auto-aligned API client for EvidenceEU backend.
 * Types derived from docs/api/openapi.json (EvidenceEU API v1).
 *
 * All components call through this module — never inline fetch() with hardcoded shapes.
 */

import { API_BASE } from "@/lib/config";
import { client as generatedClient } from "./schema/client.gen";
import type {
  DocumentClassification as GeneratedDocumentClassification,
  DocumentUploadResponse,
  HealthStatus as GeneratedHealthStatus,
  LivenessStatus as GeneratedLivenessStatus,
  PipelineStatus as GeneratedPipelineStatus,
  SearchRequest as GeneratedSearchRequest,
  SearchResult as GeneratedSearchResult,
  TranslationRequest as GeneratedTranslationRequest,
  TranslationResponse as GeneratedTranslationResponse,
} from "./schema";

const GDPR_HEADERS = { "X-GDPR-Consent": "demo" } as const;

generatedClient.setConfig({ baseUrl: API_BASE });

// ─── Types ──────────────────────────────────────────────────────────────────

export interface PageResult {
  readonly page: number;
  readonly text: string;
  readonly confidence: number | null;
}

export type OCRPage = PageResult;

export interface TranslatedPage {
  readonly page: number;
  readonly text: string;
}

export type UploadResponse = Omit<DocumentUploadResponse, "pages"> & {
  readonly pages: readonly PageResult[];
};

export type DocumentClassification = GeneratedDocumentClassification;

export type TranslateRequest = Omit<GeneratedTranslationRequest, "pages"> & {
  readonly pages?: readonly { readonly page: number; readonly text: string }[];
};

export type TranslateResponse = Omit<GeneratedTranslationResponse, "translated_pages"> & {
  readonly translated_pages?: readonly TranslatedPage[];
};

export type SearchRequest = GeneratedSearchRequest;
export type SearchResult = GeneratedSearchResult;
export type SearchResponse = GeneratedSearchResult;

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

export type HealthStatus = GeneratedHealthStatus;
export type HealthResponse = GeneratedLivenessStatus;
export type LivenessStatus = GeneratedLivenessStatus;
export type PipelineStatus = GeneratedPipelineStatus;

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

export async function checkHealth(headers?: Record<string, string>): Promise<HealthResponse> {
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
