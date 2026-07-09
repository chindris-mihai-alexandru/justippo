import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { CompareView } from "./CompareView";

vi.mock("@/hooks/useCompareState", () => ({
  useCompareState: () => ({
    status: "empty",
    blocks: [],
    compare: vi.fn(),
    reset: vi.fn(),
  }),
}));

describe("CompareView", () => {
  it("renders empty state heading", () => {
    render(<CompareView />);
    expect(screen.getByText("Compare Documents")).toBeDefined();
  });
});
