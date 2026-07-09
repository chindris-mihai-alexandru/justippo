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
    mockFetch.mockResolvedValue({ ok: true });
    const { result } = renderHook(() => useHealth());
    expect(result.current.status).toBe("connecting");
    await waitFor(() => expect(result.current.status).toBe("healthy"));
    expect(result.current.isDemoMode).toBe(false);
  });

  it("returns demo-mode after 3 failures", async () => {
    mockFetch.mockRejectedValue(new Error("network"));
    const { result } = renderHook(() => useHealth());
    await waitFor(() => expect(result.current.status).toBe("demo-mode"), { timeout: 10000 });
    expect(result.current.isDemoMode).toBe(true);
  });

  it("retries on non-ok response", async () => {
    mockFetch.mockResolvedValue({ ok: false });
    const { result } = renderHook(() => useHealth());
    await waitFor(() => expect(result.current.status).toBe("demo-mode"), { timeout: 10000 });
    expect(mockFetch).toHaveBeenCalledTimes(3);
  });
});
