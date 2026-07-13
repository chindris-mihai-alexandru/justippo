import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { DashboardView } from "./DashboardView";

vi.mock("@/context/OfflineModeContext", () => ({
  useOfflineMode: () => ({
    status: "healthy",
    isOfflineMode: false,
    fallbackData: null,
    retry: vi.fn(),
  }),
}));

describe("DashboardView", () => {
  it("renders heading", () => {
    render(<DashboardView forcedState="success" />);
    expect(screen.getByText("Dashboard")).toBeDefined();
  });

  it("shows recent activity in success state", () => {
    render(<DashboardView forcedState="success" />);
    expect(screen.getByText("Recent Activity")).toBeDefined();
  });

  it("renders empty state with upload CTA", () => {
    render(<DashboardView forcedState="empty" />);
    expect(screen.getByText("Upload your first document")).toBeDefined();
  });

  it("renders error state without backend jargon", () => {
    render(<DashboardView forcedState="error" />);
    expect(screen.getByRole("alert")).toHaveTextContent("Unable to load dashboard data");
    expect(screen.queryByText(/backend/i)).toBeNull();
  });

  it("does not show demo mode copy", () => {
    render(<DashboardView forcedState="success" />);
    expect(screen.queryByText(/demo mode/i)).toBeNull();
  });
});
