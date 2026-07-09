import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { HeroSection } from "./HeroSection";

describe("HeroSection", () => {
  it("renders headline", () => {
    render(<HeroSection headline="Test Headline" subheadline="Sub" status="healthy" />);
    expect(screen.getByText("Test Headline")).toBeDefined();
  });

  it("shows connecting status", () => {
    render(<HeroSection headline="H" subheadline="S" status="connecting" />);
    expect(screen.getByText(/Connecting/)).toBeDefined();
  });

  it("shows demo mode badge", () => {
    render(<HeroSection headline="H" subheadline="S" status="demo-mode" />);
    expect(screen.getByText(/Demo mode/)).toBeDefined();
  });
});
