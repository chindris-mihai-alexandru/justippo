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
 * TODO: Sprint 2 — implement translateDocument(), getTranslationStatus()
 * TODO: Sprint 3 — implement createExchangeRoom(), listRoomDocuments()
 */

import type { SupportedLanguage } from "@/types";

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

export async function uploadDocument(
  file: File,
  targetLanguage: SupportedLanguage = "en"
): Promise<{ documentId: string }> {
  // TODO: #19 — finalize integration once backend is fully wired.
  // This client already hits the real POST /api/v1/documents/ endpoint shape.
  const formData = new FormData();
  formData.append("file", file);
  formData.append("target_lang", targetLanguage);

  const res = await fetch(`${API_BASE}/api/v1/documents/`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = (await res.json().catch(() => ({}))) as { detail?: string };
    throw new Error(err.detail || `Upload failed (${res.status})`);
  }

  const data = (await res.json()) as { doc_id: string };
  return { documentId: data.doc_id };
}

export async function translateDocument(
  documentId: string,
  targetLanguage: string
): Promise<TranslationJob> {
  // TODO: Sprint 2 — POST /api/v1/translate/
  void documentId;
  void targetLanguage;
  throw new Error("Sprint 2 — translation request not implemented");
}

// ── Sprint 3 ──────────────────────────────────────────────────────────────────

export async function createExchangeRoom(
  documentId: string,
  recipientMatrixId: string
): Promise<{ roomId: string; matrixRoomUrl: string }> {
  // TODO: Sprint 3 — POST /api/v1/exchange/rooms
  void documentId;
  void recipientMatrixId;
  throw new Error("Sprint 3 — exchange room creation not implemented");
}
