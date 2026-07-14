import { act, renderHook, waitFor } from "@testing-library/react";
import type { FormEvent } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const stream = vi.hoisted(() => ({
  results: [] as Array<Record<string, unknown>>,
  answer: "",
  answerError: null as string | null,
  status: "empty" as "empty" | "loading" | "success" | "error",
  isStreaming: false,
  error: null as string | null,
  search: vi.fn(),
  retry: vi.fn(),
  reset: vi.fn(),
}));

vi.mock("@/context/AuthContext", () => ({
  useAuth: () => ({ isAuthenticated: true, isLoading: false }),
}));

vi.mock("@/hooks/useSearchSSE", () => ({
  useSearchSSE: () => stream,
}));

import { useChatView } from "./useChatView";

describe("useChatView", () => {
  beforeEach(() => {
    stream.results = [];
    stream.answer = "";
    stream.answerError = null;
    stream.status = "empty";
    stream.isStreaming = false;
    stream.error = null;
    stream.search.mockReset();
    stream.retry.mockReset();
  });

  it("submits a trimmed independent RAG question", () => {
    const { result } = renderHook(() => useChatView());

    act(() => {
      result.current.setQuery("  Spanish remote-work tax rules  ");
    });
    act(() => {
      result.current.handleSubmit({
        preventDefault: vi.fn(),
      } as unknown as FormEvent<HTMLFormElement>);
    });

    expect(stream.search).toHaveBeenCalledWith("Spanish remote-work tax rules");
    expect(result.current.messages[0]).toMatchObject({
      role: "user",
      content: "Spanish remote-work tax rules",
    });
    expect(result.current.messages[1]).toMatchObject({ role: "assistant", content: "" });
    expect(result.current.query).toBe("");
  });

  it("streams the grounded answer and verified citation into the active turn", async () => {
    const { result, rerender } = renderHook(() => useChatView());
    act(() => {
      result.current.setQuery("residence rights");
    });
    act(() => {
      result.current.handleSubmit({
        preventDefault: vi.fn(),
      } as unknown as FormEvent<HTMLFormElement>);
    });

    stream.results = [
      {
        id: "result-1",
        text: "Residence rights are governed by Directive 2004/38/EC.",
        rank: 1,
        source_url: "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32004L0038",
        source_title: "Directive 2004/38/EC",
      },
    ];
    stream.answer = "EU citizens retain residence rights under the directive.";
    stream.status = "success";
    stream.isStreaming = false;
    rerender();

    await waitFor(() => {
      expect(result.current.messages[1]).toMatchObject({
        role: "assistant",
        content: "EU citizens retain residence rights under the directive.",
        sources: [
          {
            title: "Directive 2004/38/EC",
            url: "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32004L0038",
          },
        ],
      });
    });
  });

  it("falls back to the top retrieved excerpt when no generated answer is available", async () => {
    const { result, rerender } = renderHook(() => useChatView());
    act(() => {
      result.current.setQuery("residence rights");
    });
    act(() => {
      result.current.handleSubmit({
        preventDefault: vi.fn(),
      } as unknown as FormEvent<HTMLFormElement>);
    });

    stream.results = [
      {
        id: "result-1",
        text: "Residence rights are governed by Directive 2004/38/EC.",
        rank: 1,
      },
    ];
    stream.status = "success";
    stream.isStreaming = false;
    rerender();

    await waitFor(() => {
      expect(result.current.messages[1].content).toBe(
        "Residence rights are governed by Directive 2004/38/EC."
      );
    });
  });
});
