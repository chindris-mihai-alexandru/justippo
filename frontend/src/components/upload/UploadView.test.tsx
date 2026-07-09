import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { UploadView } from "./UploadView";

vi.mock("@/hooks/useUploadState", () => ({
  useUploadState: () => ({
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

describe("UploadView", () => {
  it("renders dropzone in empty state", () => {
    render(<UploadView />);
    expect(screen.getByText("Drag & drop your document here")).toBeDefined();
  });

  it("shows file type hint", () => {
    render(<UploadView />);
    expect(screen.getByText(/PDF, DOCX, PNG/)).toBeDefined();
  });
});
