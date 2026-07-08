// SPDX-License-Identifier: MIT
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

import type {
  DocumentUploadResult,
  PageContent,
  SupportedLanguage,
  TranslationJobType,
} from "@/types";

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
  onError?: (error: Error) => void,
  onAnswer?: (answer: string, model: string, processingTimeMs: number) => void
): () => void {
  const url = new URL(`${API_BASE}/api/v1/search/`);
  url.searchParams.set("q", query);
  url.searchParams.set("language", language);
  url.searchParams.set("gdpr_consent", getGdprConsent());

  const sources: SearchResult["sources"] = [];
  let eventSource: EventSource | null = null;
  let isClosed = false;
  let retryCount = 0;
  const MAX_RETRIES = 3;

  function connect() {
    if (isClosed) return;

    eventSource = new EventSource(url.toString());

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

    eventSource.addEventListener("answer", (e: any) => {
      try {
        const data = JSON.parse(e.data);
        if (onAnswer && data.answer) {
          onAnswer(data.answer, data.model || "", data.processing_time_ms || 0);
        }
      } catch (err) {
        console.error("Failed to parse SSE answer", err);
      }
    });

    eventSource.addEventListener("answer_error", (e: any) => {
      try {
        const data = JSON.parse(e.data);
        console.warn("Answer generation failed:", data.message);
      } catch (err) {
        console.warn("Answer generation failed (unparseable event)");
      }
    });

    eventSource.addEventListener("error", (e: any) => {
      if (isClosed) return;

      let errMsg = "SSE connection failed.";
      let isFatal = false;

      if (e.data) {
        try {
          const data = JSON.parse(e.data);
          if (data.message) {
            errMsg = data.message;
            console.error("SSE custom error:", data.message);
            isFatal = true; // Upstream errors are fatal, no reconnect
          }
        } catch (err) {}
      }

      eventSource?.close();

      if (isFatal || retryCount >= MAX_RETRIES) {
        if (onError) onError(new Error(errMsg));
        isClosed = true;
      } else {
        // Reconnect with exponential backoff (2s, 4s, 8s)
        const delay = 2000 * Math.pow(2, retryCount);
        retryCount++;
        console.log(
          `Connection lost. Retrying in ${delay}ms... (Attempt ${retryCount}/${MAX_RETRIES})`
        );
        setTimeout(connect, delay);
      }
    });

    eventSource.addEventListener("done", () => {
      isClosed = true;
      eventSource?.close();
      onDone(sources);
    });
  }

  connect();

  return () => {
    isClosed = true;
    if (eventSource) {
      eventSource.close();
    }
  };
}

// ── Sprint 2 ──────────────────────────────────────────────────────────────────

export async function uploadDocument(
  file: File,
  targetLanguage: SupportedLanguage = "en"
): Promise<DocumentUploadResult> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("target_lang", targetLanguage);

  const res = await fetch(`${API_BASE}/api/v1/documents/`, {
    method: "POST",
    headers: getHeaders(),
    body: formData,
  });

  if (!res.ok) {
    if (process.env.NEXT_PUBLIC_DEMO_MODE === "true") {
      console.warn("API failed, falling back to static demo data:", res.statusText);
      const fallbackRes = await fetch("/demo-fallback.json");
      const fallbackData = await fallbackRes.json();
      const doc = fallbackData.document;
      return {
        documentId: doc.id,
        pageCount: 1,
        pages: [
          {
            page: 1,
            text: doc.ocr_text,
            confidence: doc.confidence,
          },
        ],
        classification: {
          documentType: "form",
          languageCode: "en",
          qualityScore: 1.0,
          confidence: 0.95,
        },
      };
    }
    const err = (await res.json().catch(() => ({}))) as { detail?: string };
    throw new Error(err.detail || `Upload failed (${res.status})`);
  }

  const data = (await res.json()) as {
    doc_id: string;
    page_count: number;
    pages: Array<{ page: number; text: string; confidence: number | null }>;
    classification: {
      document_type: string;
      language_code: string;
      quality_score: number;
      confidence: number;
    };
  };

  return {
    documentId: data.doc_id,
    pageCount: data.page_count,
    pages: data.pages,
    classification: {
      documentType: data.classification.document_type,
      languageCode: data.classification.language_code,
      qualityScore: data.classification.quality_score,
      confidence: data.classification.confidence,
    },
  };
}

export async function translateDocument(
  documentId: string,
  targetLanguage: string,
  pages?: PageContent[]
): Promise<TranslationJobType> {
  const res = await fetch(`${API_BASE}/api/v1/translate/`, {
    method: "POST",
    headers: getHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify({
      document_id: documentId,
      source_language: "auto",
      target_language: targetLanguage,
      preserve_layout: true,
      pages: pages ?? null,
    }),
  });

  if (!res.ok) {
    if (process.env.NEXT_PUBLIC_DEMO_MODE === "true") {
      console.warn("Translation failed, falling back to static demo data:", res.statusText);
      const fallbackRes = await fetch("/demo-fallback.json");
      const fallbackData = await fallbackRes.json();
      const data = fallbackData.translate;
      return {
        jobId: data.jobId,
        status: data.status as TranslationJobType["status"],
        translatedPages: data.translatedPages,
        downloadUrl: data.downloadUrl,
      };
    }
    const err = (await res.json().catch(() => ({}))) as { detail?: string };
    throw new Error(err.detail || `Translation failed (${res.status})`);
  }

  const data = (await res.json()) as {
    job_id: string;
    status: string;
    translated_pages?: Array<{ page: number; text: string }>;
    download_url?: string;
    error?: string;
  };

  return {
    jobId: data.job_id,
    status: data.status as TranslationJobType["status"],
    translatedPages: data.translated_pages,
    downloadUrl: data.download_url,
    error: data.error,
  };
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
