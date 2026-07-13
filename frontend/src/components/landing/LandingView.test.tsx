import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { LandingView } from "./LandingView";

describe("LandingView", () => {
  it("renders success narrative", () => {
    render(<LandingView forcedState="success" />);
    expect(screen.getByText("Document intelligence for a borderless Europe.")).toBeDefined();
    expect(screen.getByText("Built for EU compliance")).toBeDefined();
    expect(screen.getByText("Start for free. No credit card required.")).toBeDefined();
    expect(screen.getByRole("navigation", { name: "EvidenceEU journey" })).toBeDefined();
    expect(screen.getAllByRole("link", { name: /Trust by design/ })).toHaveLength(1);
  });

  it("renders loading state", () => {
    render(<LandingView forcedState="loading" />);
    expect(screen.getByLabelText("Loading landing page")).toBeDefined();
  });

  it("renders error state", () => {
    render(<LandingView forcedState="error" />);
    expect(screen.getByRole("alert")).toBeDefined();
  });

  it("renders empty state", () => {
    render(<LandingView forcedState="empty" />);
    expect(screen.getByText("Welcome to EvidenceEU")).toBeDefined();
  });
});
