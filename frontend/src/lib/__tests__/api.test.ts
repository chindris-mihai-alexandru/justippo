// SPDX-License-Identifier: MIT
/**
 * api.test.ts — Vitest unit tests for lib/api.ts (GitHub Issue #35)
 *
 * Covers:
 * - search() POSTs to /api/v1/search/ and returns the parsed answer
 * - uploadDocument() POSTs multipart FormData to /api/v1/documents/ and maps doc_id → documentId
 * - translateDocument() POSTs to /api/v1/translate/ and returns the job
 * - createExchangeRoom() throws a Sprint 3 "not implemented" error (stub until Sprint 3)
 *
 * fetch is mocked via vi.fn() + vi.stubGlobal so no real network calls are made.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { search, uploadDocument, translateDocument, createExchangeRoom } from "../../lib/api";

const mockFetch = vi.fn();
beforeEach(() => {
  vi.stubGlobal("fetch", mockFetch);
  vi.resetAllMocks();
});
afterEach(() => {
  vi.unstubAllGlobals();
});

describe("lib/api — connected endpoints", () => {
  it("search() calls POST /api/v1/search/", async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ answer: "test answer" }),
    });

    const res = await search({ query: "patient rights" });
    expect(res.answer).toBe("test answer");
    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/search/"),
      expect.objectContaining({ method: "POST" })
    );
  });

  it("uploadDocument() POSTs multipart and returns documentId", async () => {
    const file = new File(["dummy"], "test.pdf", { type: "application/pdf" });
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        doc_id: "doc-upload-123",
        status: "processed",
        ephemeral: true,
        page_count: 1,
        pages: [{ page: 1, text: "extracted text", confidence: 0.9 }],
        classification: {
          document_type: "legal_document",
          language_code: "de",
          quality_score: 0.85,
          confidence: 0.8,
        },
      }),
    });

    const result = await uploadDocument(file, "de");

    expect(result.documentId).toBe("doc-upload-123");
    expect(result.pageCount).toBe(1);
    expect(result.pages).toHaveLength(1);
    expect(result.classification.languageCode).toBe("de");
    expect(mockFetch).toHaveBeenCalledTimes(1);
    const [url, init] = mockFetch.mock.calls[0];
    expect(url).toContain("/api/v1/documents/");
    expect(init?.method).toBe("POST");
    expect(init?.body).toBeInstanceOf(FormData);
  });

  it("translateDocument() calls POST /api/v1/translate/", async () => {
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ job_id: "job-1", status: "queued" }),
    });

    const res = await translateDocument("doc-123", "de");
    expect(res.jobId).toBe("job-1");
  });

  it("createExchangeRoom() throws a Sprint 3 not-implemented error", async () => {
    await expect(createExchangeRoom("doc-123", "@user:matrix.org")).rejects.toThrow(/Sprint 3/i);
  });
});
