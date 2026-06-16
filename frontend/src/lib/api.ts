/**
 * API Client — Typed fetch wrapper for EvidenceEU backend (Sprint 1)
 *
 * Purpose: Centralizes all HTTP calls to the FastAPI backend.
 * Provides typed request/response functions for search, documents,
 * translation, and exchange endpoints.
 *
 * All requests route through NEXT_PUBLIC_API_URL (set in .env.local).
 *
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

/** Safely read GDPR consent from localStorage (graceful in SSR/test). */
function getGdprConsent(): string {
  try {
    if (typeof window !== "undefined" && window.localStorage) {
      return localStorage.getItem("gdpr-consent") || "true";
    }
  } catch {
    // localStorage may be blocked (privacy mode) or unavailable in test/SSR
  }
  return "true";
}

/** Build headers dict with GDPR consent + any extras. */
function getHeaders(extraHeaders: Record<string, string> = {}): Record<string, string> {
  return { "X-GDPR-Consent": getGdprConsent(), ...extraHeaders };
}

// ── Sprint 1 ──────────────────────────────────────────────────────────────────

export async function search(request: SearchRequest): Promise<SearchResult> {
  const res = await fetch(`${API_BASE}/api/v1/search/`, {
    method: "POST",
    headers: getHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify(request),
  });
  if (!res.ok) {
    throw new Error(`Search failed: ${res.statusText}`);
  }
  return res.json();
}

export function searchStream(
  query: string,
  language: string,
  onToken: (token: string) => void,
  onDone: (sources: SearchResult["sources"]) => void,
  onError?: (error: Error) => void
): () => void {
  const url = new URL(`${API_BASE}/api/v1/search/`);
  url.searchParams.set("q", query);
  url.searchParams.set("language", language);

  url.searchParams.set("gdpr_consent", getGdprConsent());

  const eventSource = new EventSource(url.toString());
  const sources: SearchResult["sources"] = [];

  eventSource.addEventListener("result", (e: any) => {
    try {
      const data = JSON.parse(e.data);
      if (data.text) onToken(data.text);
      else if (data.message) onToken(data.message);
    } catch (err) {
      console.error("Failed to parse SSE result", err);
    }
  });

  eventSource.addEventListener("source", (e: any) => {
    try {
      const data = JSON.parse(e.data);
      sources.push(data);
    } catch (err) {
      console.error("Failed to parse SSE source", err);
    }
  });

  eventSource.addEventListener("error", (e: any) => {
    let errMsg = "SSE connection failed.";
    // Can be an EventSource generic error or our custom 'error' frame
    if (e.data) {
      try {
        const data = JSON.parse(e.data);
        if (data.message) {
          errMsg = data.message;
          console.error("SSE custom error:", data.message);
        }
      } catch (err) {}
    } else {
      console.error("SSE connection error", e);
    }
    if (onError) {
      onError(new Error(errMsg));
    }
    eventSource.close();
  });

  eventSource.addEventListener("done", () => {
    onDone(sources);
    eventSource.close();
  });

  return () => {
    eventSource.close();
  };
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
    headers: getHeaders(),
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
  const res = await fetch(`${API_BASE}/api/v1/translate/`, {
    method: "POST",
    headers: getHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify({ document_id: documentId, target_language: targetLanguage }),
  });

  if (!res.ok) {
    throw new Error(`Translation failed: ${res.statusText}`);
  }

  return res.json();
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
