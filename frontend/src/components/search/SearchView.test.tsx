import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { SearchView } from "./SearchView";

vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(),
}));

vi.mock("@/hooks/useSearchSSE", () => ({
  useSearchSSE: () => ({
    results: [],
    status: "empty",
    error: null,
    retry: vi.fn(),
    search: vi.fn(),
    reset: vi.fn(),
  }),
}));

describe("SearchView", () => {
  it("renders search form", () => {
    render(<SearchView />);
    expect(screen.getByRole("search")).toBeDefined();
  });

  it("shows empty state text", () => {
    render(<SearchView />);
    expect(screen.getByText(/Start typing to search/)).toBeDefined();
  });
});
