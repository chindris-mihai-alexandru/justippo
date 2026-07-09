import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { TranslationView } from "./TranslationView";

vi.mock("@/hooks/useTranslationState", () => ({
  useTranslationState: () => ({
    status: "empty",
    result: null,
    error: null,
    isTruncated: false,
    translate: vi.fn(),
    reset: vi.fn(),
  }),
}));

describe("TranslationView", () => {
  it("renders empty state with upload CTA", () => {
    render(<TranslationView />);
    expect(screen.getByText("Upload Document")).toBeDefined();
  });
});
