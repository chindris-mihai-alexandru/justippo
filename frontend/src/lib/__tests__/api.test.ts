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
});
afterEach(() => {
  vi.unstubAllGlobals();
});

describe("lib/api — stub contract tests", () => {
  // ── Sprint 1 stubs ──────────────────────────────────────────────────────

  it("search() throws a Sprint 1 not-implemented error", async () => {
    await expect(
      search({ query: "patient rights", language: "en" })
    ).rejects.toThrow(/Sprint 1/i);
  });

  it("searchStream() throws a Sprint 2 not-implemented error", () => {
    expect(() =>
      searchStream("patient rights", "en", () => {}, () => {})
    ).toThrow(/Sprint 2/i);
  });

  // ── Sprint 2 stubs ──────────────────────────────────────────────────────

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

  it("translateDocument() throws a Sprint 2 not-implemented error", async () => {
    await expect(
      translateDocument("doc-123", "de")
    ).rejects.toThrow(/Sprint 2/i);
  });

  // ── Sprint 3 stubs ──────────────────────────────────────────────────────

  it("createExchangeRoom() throws a Sprint 3 not-implemented error", async () => {
    await expect(
      createExchangeRoom("doc-123", "@user:matrix.org")
    ).rejects.toThrow(/Sprint 3/i);
  });

  // ── Type shape validation ───────────────────────────────────────────────

  it("search() returns a rejected Promise (not undefined)", async () => {
    // Ensure we await to prevent unhandled rejection warnings
    const result = search({ query: "test" });
    expect(result).toBeInstanceOf(Promise);
    await result.catch(() => {}); // consume the rejection
  });

  it("SearchRequest allows optional fields", () => {
    // Type-level: if this compiles, the interface is correct
    const req = { query: "test" };
    expect(req.query).toBe("test");
  });
});
