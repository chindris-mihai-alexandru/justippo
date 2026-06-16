/**
 * api.test.ts — Vitest unit tests for lib/api.ts (GitHub Issue #35)
 *
 * Covers:
 * - search() throws the expected "not implemented" error (Sprint 1 stub)
 * - searchStream() throws the expected "not implemented" error (Sprint 2 stub)
 * - uploadDocument() throws the expected "not implemented" error (Sprint 2 stub)
 * - translateDocument() throws the expected "not implemented" error (Sprint 2 stub)
 * - createExchangeRoom() throws the expected "not implemented" error (Sprint 3 stub)
 *
 * NOTE: These tests verify the stubs are correctly shaped and will fail fast
 * when real implementations are added without removing the throw. They serve
 * as a contract boundary — each will be replaced with a real fetch-mock test
 * in Sprint 2 / Sprint 3 as each function is implemented.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import {
  search,
  searchStream,
  uploadDocument,
  translateDocument,
  createExchangeRoom,
} from "../../lib/api";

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
      json: async () => ({ doc_id: "doc-upload-123" }),
    });

    const result = await uploadDocument(file, "de");

    expect(result).toEqual({ documentId: "doc-upload-123" });
    expect(mockFetch).toHaveBeenCalledTimes(1);
    const [url, init] = mockFetch.mock.calls[0];
    expect(url).toContain("/api/v1/documents/");
    expect(init?.method).toBe("POST");
    expect(init?.body).toBeInstanceOf(FormData);
  });

  it("translateDocument() calls POST /api/v1/translate/", async () => {
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ jobId: "job-1", status: "queued" }),
    });

    const res = await translateDocument("doc-123", "de");
    expect(res.jobId).toBe("job-1");
  });

  it("createExchangeRoom() throws a Sprint 3 not-implemented error", async () => {
    await expect(createExchangeRoom("doc-123", "@user:matrix.org")).rejects.toThrow(/Sprint 3/i);
  });
});
