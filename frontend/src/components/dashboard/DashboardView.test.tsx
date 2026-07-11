import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { DashboardView } from "./DashboardView";

vi.mock("@/context/DemoContext", () => ({
  useDemo: () => ({ status: "healthy", isDemoMode: false, fallbackData: null }),
}));

vi.mock("@/context/AuthContext", () => ({
  useAuth: () => ({ isAuthenticated: true, isLoading: false, login: vi.fn(), logout: vi.fn() }),
}));

describe("DashboardView", () => {
  it("renders heading", () => {
    render(<DashboardView />);
    expect(screen.getByText("Dashboard")).toBeDefined();
  });

  it("shows recent activity", () => {
    render(<DashboardView />);
    expect(screen.getByText("Recent Activity")).toBeDefined();
  });
});
