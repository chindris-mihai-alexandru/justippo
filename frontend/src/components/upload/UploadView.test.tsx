import { fireEvent, render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { UploadView } from "./UploadView";
import { UPLOAD_HISTORY } from "@/data/mockData";

vi.mock("@/hooks/useUpload", () => ({
  useUpload: () => ({
    status: "empty",
    result: null,
    error: null,
    upload: vi.fn(),
    reset: vi.fn(),
  }),
}));

vi.mock("@/hooks/useDragAndDrop", () => ({
  useDragAndDrop: () => ({
    isDragging: false,
    file: null,
    onDragEnter: vi.fn(),
    onDragLeave: vi.fn(),
    onDragOver: vi.fn(),
    onDrop: vi.fn(),
    onFileSelect: vi.fn(),
    clearFile: vi.fn(),
  }),
}));

vi.mock("@/hooks/useUploadHistory", () => ({
  useUploadHistory: () => ({
    history: UPLOAD_HISTORY,
    recordUpload: vi.fn(),
  }),
}));

describe("UploadView", () => {
  it("renders dropzone in empty state", () => {
    render(<UploadView />);
    expect(screen.getByText("Drag and drop your document here")).toBeDefined();
  });

  it("shows GDPR consent checkbox", () => {
    render(<UploadView />);
    expect(screen.getByTestId("upload-gdpr-consent")).toBeDefined();
  });

  it("shows upload history", () => {
    render(<UploadView />);
    expect(screen.getByText("Recent uploads")).toBeDefined();
    expect(screen.getAllByTestId("upload-history-item").length).toBe(UPLOAD_HISTORY.length);
  });

  it("uses the unified translation entry without upload history", () => {
    render(<UploadView context="translation" />);
    expect(screen.getByRole("heading", { name: "Translate document" })).toBeDefined();
    expect(screen.queryByText("Recent uploads")).toBeNull();
    expect(screen.queryByTestId("upload-lang-select")).toBeNull();
  });

  it("renders success state with confidence badges", () => {
    render(<UploadView forcedState="success" />);
    expect(screen.getByTestId("upload-avg-confidence")).toBeDefined();
    expect(screen.getByText(/Preview limited to first 120 characters/)).toBeDefined();
    expect(screen.getAllByText("96%").length).toBeGreaterThan(0);
    expect(screen.getAllByText("58%").length).toBeGreaterThan(0);
  });

  it("selects a target language after OCR and continues to translation", () => {
    const onContinue = vi.fn();
    render(<UploadView context="translation" forcedState="success" onContinue={onContinue} />);

    fireEvent.change(screen.getByTestId("translation-lang-select"), {
      target: { value: "fr" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Continue to translation" }));

    expect(onContinue).toHaveBeenCalledWith("fr", null);
  });

  it("renders loading state with skeleton", () => {
    render(<UploadView forcedState="loading" />);
    expect(screen.getByLabelText("Uploading document")).toBeDefined();
  });

  it("renders error state without demo copy", () => {
    render(<UploadView forcedState="error" />);
    expect(screen.getByRole("alert")).toBeDefined();
    expect(screen.queryByText(/demo/i)).toBeNull();
  });
});
