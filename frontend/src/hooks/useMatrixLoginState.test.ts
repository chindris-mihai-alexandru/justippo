import { renderHook, act } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { useMatrixLoginState } from "./useMatrixLoginState";

describe("useMatrixLoginState", () => {
  it("starts in idle state", () => {
    const onSuccess = vi.fn();
    const { result } = renderHook(() => useMatrixLoginState({ onSuccess }));
    expect(result.current.status).toBe("idle");
    expect(result.current.error).toBeNull();
  });

  it("transitions to loading on submit", () => {
    vi.useFakeTimers();
    const onSuccess = vi.fn();
    const { result } = renderHook(() => useMatrixLoginState({ onSuccess }));
    act(() => {
      result.current.submit();
    });
    expect(result.current.status).toBe("loading");
    vi.useRealTimers();
  });

  it("calls onSuccess after timeout", () => {
    vi.useFakeTimers();
    const onSuccess = vi.fn();
    const { result } = renderHook(() => useMatrixLoginState({ onSuccess }));
    act(() => {
      result.current.submit();
    });
    act(() => {
      vi.advanceTimersByTime(1000);
    });
    expect(result.current.status).toBe("success");
    expect(onSuccess).toHaveBeenCalledOnce();
    vi.useRealTimers();
  });
});
