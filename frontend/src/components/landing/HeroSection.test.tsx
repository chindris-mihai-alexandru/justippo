import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { HeroSection } from "./HeroSection";

describe("HeroSection", () => {
  it("renders headline", () => {
    render(<HeroSection headline="Test Headline" subheadline="Sub" />);
    expect(screen.getByText("Test Headline")).toBeDefined();
  });

  it("does not render backend status copy", () => {
    render(<HeroSection headline="H" subheadline="S" />);
    expect(screen.queryByText(/Connecting to backend/)).toBeNull();
    expect(screen.queryByText(/Demo mode/)).toBeNull();
  });
});
