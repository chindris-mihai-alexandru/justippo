import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { BottomNav } from "./BottomNav";

describe("BottomNav", () => {
  it("renders mobile navigation", () => {
    render(<BottomNav />);
    expect(screen.getByLabelText("Mobile navigation")).toBeDefined();
  });

  it("renders nav items", () => {
    render(<BottomNav />);
    expect(screen.getByText("Search")).toBeDefined();
    expect(screen.getByText("Chat")).toBeDefined();
    expect(screen.getByText("Translate")).toBeDefined();
    expect(screen.getByText("Dashboard")).toBeDefined();
    expect(screen.getByText("Exchange")).toBeDefined();
    expect(screen.queryByText("Upload")).toBeNull();
  });
});
