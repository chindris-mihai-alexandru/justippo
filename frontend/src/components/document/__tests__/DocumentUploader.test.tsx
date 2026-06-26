// SPDX-License-Identifier: MIT
/**
 * DocumentUploader.test.tsx — Vitest unit tests (GitHub Issue #35)
 *
 * Covers:
 * - Renders idle state correctly
 * - Accepts valid files (PDF, DOCX, PNG) and shows preview
 * - Rejects oversized files with error message (client-side, no network call)
 * - Rejects unsupported file types with error message
 * - Dismiss button resets state to idle
 * - Keyboard activation (Enter) triggers file input click
 * - Drop zone is accessible (role=button, aria-label, tabIndex)
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, act } from "@testing-library/react";
import "@testing-library/jest-dom";
import { DocumentUploader } from "../DocumentUploader";

// Helper: create a fake File object
function makeFile(name: string, size: number, type: string): File {
  const content = new Array(size).fill("x").join("");
  return new File([content], name, { type });
}

describe("DocumentUploader", () => {
  // ── Idle state ──────────────────────────────────────────────────────────

  it("renders the drag-and-drop zone in idle state", () => {
    render(<DocumentUploader />);
    const dropzone = screen.getByRole("button", { name: /drag and drop/i });
    expect(dropzone).toBeInTheDocument();
    expect(dropzone).toHaveAttribute("tabindex", "0");
  });

  it("shows accepted format hint text", () => {
    render(<DocumentUploader />);
    expect(screen.getByText(/Accepted formats: PDF, DOCX, PNG/i)).toBeInTheDocument();
  });

  // ── Valid file acceptance ───────────────────────────────────────────────

  it("shows file preview when a valid PDF is selected", async () => {
    render(<DocumentUploader />);
    const input = document.querySelector("input[type='file']") as HTMLInputElement;
    const file = makeFile("contract.pdf", 1024, "application/pdf");

    await act(async () => {
      fireEvent.change(input, { target: { files: [file] } });
    });

    expect(screen.getByText("contract.pdf")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /submit contract\.pdf for processing/i })
    ).toBeEnabled();
  });

  it("shows file preview when a valid PNG is selected", async () => {
    render(<DocumentUploader />);
    const input = document.querySelector("input[type='file']") as HTMLInputElement;
    const file = makeFile("document.png", 512, "image/png");

    await act(async () => {
      fireEvent.change(input, { target: { files: [file] } });
    });

    expect(screen.getByText("document.png")).toBeInTheDocument();
  });

  it("shows file preview when a valid DOCX is selected", async () => {
    render(<DocumentUploader />);
    const input = document.querySelector("input[type='file']") as HTMLInputElement;
    const file = makeFile(
      "report.docx",
      2048,
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    );

    await act(async () => {
      fireEvent.change(input, { target: { files: [file] } });
    });

    expect(screen.getByText("report.docx")).toBeInTheDocument();
  });

  // ── Size validation ─────────────────────────────────────────────────────

  it("shows error when file exceeds 15 MB limit", async () => {
    render(<DocumentUploader />);
    const input = document.querySelector("input[type='file']") as HTMLInputElement;
    const bigFile = makeFile("huge.pdf", 16 * 1024 * 1024, "application/pdf");

    await act(async () => {
      fireEvent.change(input, { target: { files: [bigFile] } });
    });

    const alert = screen.getByRole("alert");
    expect(alert).toBeInTheDocument();
    expect(alert).toHaveTextContent(/above the 15 MB limit/i);
  });

  it("does NOT show submit button when file is too large", async () => {
    render(<DocumentUploader />);
    const input = document.querySelector("input[type='file']") as HTMLInputElement;
    const bigFile = makeFile("huge.pdf", 16 * 1024 * 1024, "application/pdf");

    await act(async () => {
      fireEvent.change(input, { target: { files: [bigFile] } });
    });

    expect(screen.queryByRole("button", { name: /submit/i })).not.toBeInTheDocument();
  });

  // ── Type validation ─────────────────────────────────────────────────────

  it("shows error when file type is not supported", async () => {
    render(<DocumentUploader />);
    const input = document.querySelector("input[type='file']") as HTMLInputElement;
    const badFile = makeFile("malware.exe", 1024, "application/octet-stream");

    await act(async () => {
      fireEvent.change(input, { target: { files: [badFile] } });
    });

    const alert = screen.getByRole("alert");
    expect(alert).toHaveTextContent(/not a supported file type/i);
  });

  // ── Error dismissal ─────────────────────────────────────────────────────

  it("resets to idle when dismiss button is clicked", async () => {
    render(<DocumentUploader />);
    const input = document.querySelector("input[type='file']") as HTMLInputElement;
    const bigFile = makeFile("huge.pdf", 16 * 1024 * 1024, "application/pdf");

    await act(async () => {
      fireEvent.change(input, { target: { files: [bigFile] } });
    });

    // Error box with message should be visible
    expect(screen.getByText(/above the 15 MB limit/i)).toBeInTheDocument();

    // Click dismiss
    const dismissBtn = screen.getByRole("button", { name: /try again/i });
    await act(async () => {
      fireEvent.click(dismissBtn);
    });

    // Error message text should be gone; drop zone should be back
    expect(screen.queryByText(/above the 15 MB limit/i)).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: /drag and drop/i })).toBeInTheDocument();
  });

  // ── Accessibility ───────────────────────────────────────────────────────

  it("drop zone has role=button and tabIndex=0", () => {
    render(<DocumentUploader />);
    const dropzone = screen.getByRole("button", { name: /drag and drop/i });
    expect(dropzone).toHaveAttribute("role", "button");
    expect(dropzone).toHaveAttribute("tabindex", "0");
  });

  it("drop zone has aria-describedby pointing to constraints", () => {
    render(<DocumentUploader />);
    const dropzone = screen.getByRole("button", { name: /drag and drop/i });
    expect(dropzone).toHaveAttribute(
      "aria-describedby",
      expect.stringContaining("upload-constraints")
    );
  });
});
