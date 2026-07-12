import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { HeroSection } from "./HeroSection";

describe("HeroSection", () => {
  it("renders headline and CTAs", () => {
    render(
      <HeroSection
        headline="Document intelligence for a borderless Europe."
        subheadline="Search, translate, and exchange."
        primaryCta="Get started free"
        primaryHref="/register"
        secondaryCta="See how it works"
        secondaryHref="#how-it-works"
      />
    );
    expect(screen.getByText("Document intelligence for a borderless Europe.")).toBeDefined();
    expect(screen.getByRole("link", { name: "Get started free" })).toBeDefined();
    expect(screen.queryByText(/Connecting to backend/)).toBeNull();
    expect(screen.queryByText(/Demo mode/)).toBeNull();
  });
});
