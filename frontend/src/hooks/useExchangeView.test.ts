import { renderHook, act } from "@testing-library/react";
import type { FormEvent } from "react";
import { describe, it, expect, vi, afterEach } from "vitest";
import { useExchangeView } from "./useExchangeView";

describe("useExchangeView", () => {
  afterEach(() => {
    vi.useRealTimers();
  });

  it("starts in empty state", () => {
    const { result } = renderHook(() => useExchangeView());
    expect(result.current.viewState).toBe("empty");
    expect(result.current.room).toBeNull();
  });

  it("returns forced success room data", () => {
    const { result } = renderHook(() => useExchangeView({ forcedState: "success" }));
    expect(result.current.viewState).toBe("success");
    expect(result.current.room?.name).toBe("Residence permit review");
  });

  it("creates a room after submit", async () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useExchangeView());

    act(() => {
      result.current.setRoomName("Permit review");
    });

    act(() => {
      result.current.onCreateRoom({
        preventDefault: () => undefined,
      } as FormEvent<HTMLFormElement>);
    });

    expect(result.current.viewState).toBe("loading");

    act(() => {
      vi.advanceTimersByTime(600);
    });

    expect(result.current.viewState).toBe("success");
    expect(result.current.room?.name).toBe("Permit review");
  });
});
