import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SearchView } from "./SearchView";

vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(),
}));

vi.mock("@/hooks/useSearchPage", () => ({
  useSearchPage: () => ({
    viewState: "success",
    corpusLabel: "EN → DE",
    searchPlaceholder: "Search documents…",
    emptyText: "",
    emptyHintSuffix: "",
    results: [
      {
        id: "1",
        text: "GDPR compliance applies to all EU data controllers.",
        type: "world",
        chunk_id: "c1",
        rank: 1,
        entities: [],
        confidence: 0.95,
      },
      {
        id: "2",
        text: "Saved only: local processing rules.",
        type: "saved",
        chunk_id: "c2",
        rank: 2,
        entities: [],
        confidence: 0.82,
      },
    ],
    error: null,
    retry: vi.fn(),
    query: "GDPR",
    setQuery: vi.fn(),
    handleSubmit: vi.fn((e) => e.preventDefault()),
  }),
}));

vi.mock("@/context/AuthContext", () => ({
  useAuth: () => ({
    isAuthenticated: true,
    isLoading: false,
    login: vi.fn(),
    logout: vi.fn(),
    loginWithCredentials: vi.fn(),
  }),
}));

describe("SearchView authenticated", () => {
  it("shows search results with confidence and citation", () => {
    render(<SearchView forcedState="success" />);
    expect(screen.getAllByText(/confidence/).length).toBeGreaterThan(0);
    expect(screen.getAllByText("View cited document").length).toBeGreaterThan(0);
  });

  it("renders result text content", () => {
    render(<SearchView forcedState="success" />);
    expect(screen.getByText(/GDPR compliance/)).toBeTruthy();
    expect(screen.getByText(/Saved only/)).toBeTruthy();
  });
});
