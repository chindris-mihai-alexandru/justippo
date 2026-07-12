import { renderHook, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { useHealth } from "./useHealth";

const mockFetch = vi.fn();
global.fetch = mockFetch;

describe("useHealth", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("returns healthy on successful fetch", async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ status: "ok" }),
    });
    const { result } = renderHook(() => useHealth());
    expect(result.current.status).toBe("connecting");
    await waitFor(() => expect(result.current.status).toBe("healthy"));
    expect(result.current.isOfflineMode).toBe(false);
  });

  it("returns offline mode after 3 failures and loads fallback", async () => {
    const fallbackData = { fallbackMode: true, upload: { doc_id: "test" } };
    mockFetch
      .mockRejectedValueOnce(new Error("network"))
      .mockRejectedValueOnce(new Error("network"))
      .mockRejectedValueOnce(new Error("network"))
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(fallbackData),
      });
    const { result } = renderHook(() => useHealth());
    await waitFor(() => expect(result.current.status).toBe("offline"), { timeout: 10000 });
    expect(result.current.isOfflineMode).toBe(true);
    expect(result.current.fallbackData).toEqual(fallbackData);
  });

  it("retries on non-ok response then returns error when fallback also fails", async () => {
    mockFetch.mockResolvedValue({ ok: false });
    const { result } = renderHook(() => useHealth());
    await waitFor(() => expect(result.current.status).toBe("error"), { timeout: 10000 });
    expect(result.current.isOfflineMode).toBe(false);
    expect(result.current.fallbackData).toBeNull();
    // 3 retries + 1 fallback fetch = 4 calls
    expect(mockFetch).toHaveBeenCalledTimes(4);
    expect(mockFetch).toHaveBeenLastCalledWith("/demo-fallback.json");
  });
});
