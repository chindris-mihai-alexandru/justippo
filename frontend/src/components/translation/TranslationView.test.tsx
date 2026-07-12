import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { TranslationView } from "./TranslationView";

describe("TranslationView", () => {
  it("renders empty state with upload CTA", () => {
    render(<TranslationView forcedState="empty" />);
    expect(screen.getByTestId("viewer-upload-cta")).toBeDefined();
  });

  it("renders success state with language pair badge", () => {
    render(<TranslationView forcedState="success" />);
    expect(screen.getByTestId("language-pair-badge")).toBeDefined();
    expect(screen.getByTestId("viewer-filename").textContent).toContain("residence-permit");
  });

  it("renders error state", () => {
    render(<TranslationView forcedState="error" />);
    expect(screen.getByTestId("viewer-error")).toBeDefined();
  });

  it("renders loading state", () => {
    render(<TranslationView forcedState="loading" />);
    expect(screen.getByLabelText("Translating document")).toBeDefined();
  });
});
