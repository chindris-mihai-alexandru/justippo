import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ScrollNarrative } from "./ScrollNarrative";

const STEPS = [
  { id: "challenge", label: "The challenge" },
  { id: "start", label: "Start now" },
] as const;

describe("ScrollNarrative", () => {
  it("links every journey step to its content panel", () => {
    render(
      <ScrollNarrative steps={STEPS}>
        <section>Challenge content</section>
        <section>Action content</section>
      </ScrollNarrative>
    );

    expect(screen.getByRole("navigation", { name: "EvidenceEU journey" })).toBeDefined();
    expect(screen.getByRole("link", { name: /The challenge/ })).toHaveAttribute(
      "href",
      "#challenge"
    );
    expect(screen.getByText("Challenge content")).toBeDefined();
    expect(screen.getByText("Action content")).toBeDefined();
  });

  it("rejects an incomplete step definition", () => {
    expect(() =>
      render(
        <ScrollNarrative steps={STEPS}>
          <section>Only one panel</section>
        </ScrollNarrative>
      )
    ).toThrow("one child panel for every journey step");
  });
});
