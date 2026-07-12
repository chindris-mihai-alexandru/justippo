import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { DashboardView } from "./DashboardView";

vi.mock("@/context/DemoContext", () => ({
  useDemo: () => ({
    status: "healthy",
    isDemoMode: false,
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

  it("shows workspace stats, quick actions, documents, and searches", () => {
    render(<DashboardView forcedState="success" />);
    expect(screen.getByLabelText("Workspace statistics")).toHaveTextContent("Documents processed");
    expect(screen.getByText("Quick actions")).toBeDefined();
    expect(screen.getAllByText("residence-permit.pdf").length).toBeGreaterThan(0);
    expect(screen.getByText("GDPR Germany")).toBeDefined();
  });

  it("renders empty state with upload CTA", () => {
    render(<DashboardView forcedState="empty" />);
    expect(screen.getByText("Upload your first document to get started.")).toBeDefined();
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
