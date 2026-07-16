import { fireEvent, render, screen } from "@testing-library/react";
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
        resultMode="translation"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={[]}
        sourceSections={[]}
        result={null}
        isTruncated={false}
        error={null}
        onLanguageChange={vi.fn()}
        onShowTranslation={vi.fn()}
        onShowComparison={vi.fn()}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );
    expect(screen.getByRole("button", { name: "Start translation" })).toBeDefined();
    expect(
      screen.getByText("No document loaded. Start a translation to select and process a document.")
    ).toBeDefined();
  });

  it("renders success state with language pair badge and comparison panels", () => {
    render(
      <DocumentViewer
        viewState="success"
        filename="residence-permit-application.pdf"
        sourceLang="de"
        targetLang="en"
        resultMode="compare"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={TRANSLATION_SAMPLE_SOURCE_PAGES}
        sourceSections={[]}
        result={TRANSLATION_SAMPLE_RESULT}
        isTruncated
        error={null}
        onLanguageChange={vi.fn()}
        onShowTranslation={vi.fn()}
        onShowComparison={vi.fn()}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );
    expect(screen.getByTestId("language-pair-badge")).toBeDefined();
    expect(screen.getByTestId("language-pair-source").textContent).toBe("DE");
    expect(screen.getByTestId("language-pair-target").textContent).toBe("EN");
    expect(screen.getByTestId("truncated-banner")).toBeDefined();
    expect(screen.getByTestId("viewer-panel-original-text-1-0")).toBeDefined();
    expect(screen.getByTestId("viewer-panel-translated-text-1-0")).toBeDefined();
  });

  it("defaults to a focused translated-document result mode", () => {
    const onShowComparison = vi.fn();
    render(
      <DocumentViewer
        viewState="success"
        filename="residence-permit-application.pdf"
        sourceLang="de"
        targetLang="en"
        resultMode="translation"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={TRANSLATION_SAMPLE_SOURCE_PAGES}
        sourceSections={[]}
        result={TRANSLATION_SAMPLE_RESULT}
        isTruncated={false}
        error={null}
        onLanguageChange={vi.fn()}
        onShowTranslation={vi.fn()}
        onShowComparison={onShowComparison}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );

    expect(screen.queryByTestId("viewer-panel-original")).toBeNull();
    expect(screen.getAllByTestId("viewer-panel-translated")).toHaveLength(3);
    expect(screen.getByRole("button", { name: "Translation" })).toHaveAttribute(
      "aria-pressed",
      "true"
    );
    fireEvent.click(screen.getByRole("button", { name: "Compare" }));
    expect(onShowComparison).toHaveBeenCalledOnce();
  });

  it("renders error state with retry action", () => {
    render(
      <DocumentViewer
        viewState="error"
        filename="Document"
        sourceLang="en"
        targetLang="de"
        resultMode="translation"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={[]}
        sourceSections={[]}
        result={null}
        isTruncated={false}
        error="Translation could not be completed."
        onLanguageChange={vi.fn()}
        onShowTranslation={vi.fn()}
        onShowComparison={vi.fn()}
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
        resultMode="translation"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={[{ page: 1, text: "Source section" }]}
        sourceSections={[{ page: 1, index: 0, text: "Source section" }]}
        result={null}
        isTruncated={false}
        error={null}
        onLanguageChange={vi.fn()}
        onShowTranslation={vi.fn()}
        onShowComparison={vi.fn()}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );
    expect(screen.getByLabelText("Translating document")).toBeDefined();
    expect(screen.getByText("Source section")).toBeDefined();
    expect(screen.getByLabelText("Translation pending")).toBeDefined();
  });

  it("renders aligned structured translation sections", () => {
    render(
      <DocumentViewer
        viewState="success"
        filename="form.pdf"
        sourceLang="de"
        targetLang="en"
        resultMode="compare"
        languageOptions={TARGET_LANGUAGE_OPTIONS}
        sourcePages={[{ page: 1, text: "Abschnitt eins\n\nAbschnitt zwei" }]}
        sourceSections={[]}
        result={{
          job_id: "job-sections",
          status: "done",
          translated_pages: [
            {
              page: 1,
              text: "Section one\n\nSection two",
              sections: [
                { index: 0, source_text: "Abschnitt eins", translated_text: "Section one" },
                { index: 1, source_text: "Abschnitt zwei", translated_text: "Section two" },
              ],
            },
          ],
        }}
        isTruncated={false}
        error={null}
        onLanguageChange={vi.fn()}
        onShowTranslation={vi.fn()}
        onShowComparison={vi.fn()}
        onReset={vi.fn()}
        onUploadClick={vi.fn()}
      />
    );

    expect(screen.getByText("Abschnitt eins")).toBeDefined();
    expect(screen.getByText("Section one")).toBeDefined();
    expect(screen.getByText("Abschnitt zwei")).toBeDefined();
    expect(screen.getByText("Section two")).toBeDefined();
  });
});
