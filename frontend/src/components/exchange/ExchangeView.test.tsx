import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { ExchangeView } from "./ExchangeView";

describe("ExchangeView", () => {
  it("renders heading", () => {
    render(<ExchangeView />);
    expect(screen.getByText("Exchange Room")).toBeDefined();
  });

  it("shows participants", () => {
    render(<ExchangeView />);
    expect(screen.getByText("Participants")).toBeDefined();
  });
});
