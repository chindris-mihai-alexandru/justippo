import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SearchView } from "./SearchView";

vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(),
}));

vi.mock("@/hooks/useSearch", () => ({
  useSearch: () => ({
    results: [],
    status: "empty",
    error: null,
    retry: vi.fn(),
    search: vi.fn(),
    reset: vi.fn(),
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
  it("shows search history and saved-search control", () => {
    render(<SearchView forcedState="success" />);
    expect(screen.getByLabelText("Search history")).toHaveTextContent("GDPR Germany");
    expect(screen.getByLabelText("Search history")).toHaveTextContent("Saved only");
  });

  it("renders citations and confidence metadata for results", () => {
    render(<SearchView forcedState="success" />);
    expect(screen.getAllByText(/confidence/).length).toBeGreaterThan(0);
    expect(screen.getAllByText("View cited document").length).toBeGreaterThan(0);
  });
});
