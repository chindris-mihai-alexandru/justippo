import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { ProjectLanding } from "./ProjectLanding";

vi.mock("next/image", () => ({
  default: (props: Record<string, unknown>) => {
    // eslint-disable-next-line @next/next/no-img-element, jsx-a11y/alt-text
    return <img alt="" {...props} />;
  },
}));

describe("ProjectLanding", () => {
  it("renders the project headline", () => {
    render(<ProjectLanding />);
    expect(
      screen.getByText("Multilingual document intelligence for cross-border Europe")
    ).toBeDefined();
  });

  it("links to the source repository and the builder", () => {
    render(<ProjectLanding />);
    expect(screen.getByRole("link", { name: "View the source" })).toHaveAttribute(
      "href",
      "https://github.com/Justippo/justippo"
    );
    expect(screen.getByRole("link", { name: "Meet the builder" })).toHaveAttribute(
      "href",
      "https://mihai.codes/"
    );
  });

  it("renders all three pillars", () => {
    render(<ProjectLanding />);
    expect(screen.getByText("Answers that cite their sources")).toBeDefined();
    expect(screen.getByText("GDPR by default")).toBeDefined();
    expect(screen.getByText("Built like production")).toBeDefined();
  });

  it("states the reconstruction status honestly", () => {
    render(<ProjectLanding />);
    expect(screen.getByText("v2 under active reconstruction")).toBeDefined();
  });
});
