/**
 * API Client — Typed fetch wrapper for EvidenceEU backend (Sprint 1)
 *
 * Purpose: Centralizes all HTTP calls to the FastAPI backend.
 * Provides typed request/response functions for search, documents,
 * translation, and exchange endpoints.
 *
 * All requests route through NEXT_PUBLIC_API_URL (set in .env.local).
 *
 * TODO: Sprint 1 — implement search() and searchStream()
 * TODO: Sprint 2 — implement uploadDocument(), translateDocument(), getTranslationStatus()
 * TODO: Sprint 3 — implement createExchangeRoom(), listRoomDocuments()
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface SearchRequest {
  query: string;
  language?: string;
  documentTypes?: string[];
  maxResults?: number;
}

export interface SearchResult {
  answer: string;
  sources: Array<{ title: string; url: string; excerpt: string; language: string }>;
  queryLanguage: string;
  resultLanguages: string[];
}

export interface TranslationJob {
  jobId: string;
  status: "queued" | "processing" | "done" | "failed";
  downloadUrl?: string;
}

// ── Sprint 1 ──────────────────────────────────────────────────────────────────

export async function search(request: SearchRequest): Promise<SearchResult> {
  // TODO: Sprint 1 — POST /api/v1/search/
  throw new Error("Sprint 1 — search API client not implemented");
}

export function searchStream(
  query: string,
  language: string,
  onToken: (token: string) => void,
  onDone: (sources: SearchResult["sources"]) => void
): () => void {
  // TODO: Sprint 2 — EventSource /api/v1/search/stream?query=...
  // Returns a cleanup function to close the EventSource
  throw new Error("Sprint 2 — SSE streaming search not implemented");
}

// ── Sprint 2 ──────────────────────────────────────────────────────────────────

export async function uploadDocument(file: File): Promise<{ documentId: string }> {
  // TODO: Sprint 2 — POST /api/v1/documents/upload (multipart/form-data)
  throw new Error("Sprint 2 — document upload not implemented");
}

export async function translateDocument(
  documentId: string,
  targetLanguage: string
): Promise<TranslationJob> {
  // TODO: Sprint 2 — POST /api/v1/translate/
  throw new Error("Sprint 2 — translation request not implemented");
}

// ── Sprint 3 ──────────────────────────────────────────────────────────────────

export async function createExchangeRoom(
  documentId: string,
  recipientMatrixId: string
): Promise<{ roomId: string; matrixRoomUrl: string }> {
  // TODO: Sprint 3 — POST /api/v1/exchange/rooms
  throw new Error("Sprint 3 — exchange room creation not implemented");
}
