import { renderHook, act, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { useTranslationState } from "./useTranslationState";

vi.mock("@/lib/api-generated", () => ({
  translateDocument: vi.fn(),
}));

import { translateDocument } from "@/lib/api-generated";
const mockTranslate = vi.mocked(translateDocument);

describe("useTranslationState", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("starts in empty state", () => {
    const { result } = renderHook(() => useTranslationState());
    expect(result.current.status).toBe("empty");
  });

  it("transitions to success with translated pages", async () => {
    mockTranslate.mockResolvedValue({
      job_id: "j1",
      status: "done",
      translated_pages: [{ page: 1, text: "Hallo Welt" }],
    });
    const { result } = renderHook(() => useTranslationState());
    act(() => {
      result.current.translate("doc-1", "en", "de", [{ page: 1, text: "Hello World" }]);
    });
    await waitFor(() => expect(result.current.status).toBe("success"));
    expect(result.current.result?.translated_pages?.[0].text).toBe("Hallo Welt");
    expect(result.current.isTruncated).toBe(false);
  });

  it("detects truncation suffix", async () => {
    mockTranslate.mockResolvedValue({
      job_id: "j2",
      status: "done",
      translated_pages: [{ page: 1, text: "Text hier[truncated for demo]" }],
    });
    const { result } = renderHook(() => useTranslationState());
    act(() => {
      result.current.translate("doc-1", "en", "de", [{ page: 1, text: "Long text" }]);
    });
    await waitFor(() => expect(result.current.status).toBe("success"));
    expect(result.current.isTruncated).toBe(true);
  });

  it("transitions to error on failure", async () => {
    mockTranslate.mockRejectedValue(new Error("Translation failed (500)"));
    const { result } = renderHook(() => useTranslationState());
    act(() => {
      result.current.translate("doc-1", "en", "de", [{ page: 1, text: "x" }]);
    });
    await waitFor(() => expect(result.current.status).toBe("error"));
    expect(result.current.error).toContain("Translation failed");
  });
});
