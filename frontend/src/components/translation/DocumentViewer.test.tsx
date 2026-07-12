import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { DocumentViewer } from "./DocumentViewer";
import { TRANSLATION_SAMPLE_RESULT, TRANSLATION_SAMPLE_SOURCE_PAGES } from "@/data/mockData";
import { TARGET_LANGUAGE_OPTIONS } from "@/lib/language-codes";

describe("DocumentViewer", () => {
  it("renders empty state with upload CTA", () => {
    render(
      <DocumentViewer
        viewState="empty"
        filename="Document"
        sourceLang="en"
        targetLang="de"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={[]}
        result={null}
        isTruncated={false}
        error={null}
        onLanguageChange={vi.fn()}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );
    expect(screen.getByTestId("viewer-upload-cta")).toBeDefined();
    expect(
      screen.getByText("No document loaded. Upload a document first to translate it.")
    ).toBeDefined();
  });

  it("renders success state with language pair badge and split panels", () => {
    render(
      <DocumentViewer
        viewState="success"
        filename="residence-permit-application.pdf"
        sourceLang="de"
        targetLang="en"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={TRANSLATION_SAMPLE_SOURCE_PAGES}
        result={TRANSLATION_SAMPLE_RESULT}
        isTruncated
        error={null}
        onLanguageChange={vi.fn()}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );
    expect(screen.getByTestId("language-pair-badge")).toBeDefined();
    expect(screen.getByTestId("language-pair-source").textContent).toBe("DE");
    expect(screen.getByTestId("language-pair-target").textContent).toBe("EN");
    expect(screen.getByTestId("truncated-banner")).toBeDefined();
    expect(screen.getByTestId("viewer-panel-original-text-1")).toBeDefined();
    expect(screen.getByTestId("viewer-panel-translated-text-1")).toBeDefined();
  });

  it("renders error state with retry action", () => {
    render(
      <DocumentViewer
        viewState="error"
        filename="Document"
        sourceLang="en"
        targetLang="de"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={[]}
        result={null}
        isTruncated={false}
        error="Translation could not be completed."
        onLanguageChange={vi.fn()}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );
    expect(screen.getByTestId("viewer-error").textContent).toContain(
      "Translation could not be completed."
    );
    expect(screen.getByText("Try again")).toBeDefined();
  });

  it("renders loading skeleton", () => {
    render(
      <DocumentViewer
        viewState="loading"
        filename="Document"
        sourceLang="en"
        targetLang="de"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={[]}
        result={null}
        isTruncated={false}
        error={null}
        onLanguageChange={vi.fn()}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );
    expect(screen.getByLabelText("Translating document")).toBeDefined();
  });
});
