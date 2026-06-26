// SPDX-License-Identifier: MIT
"use client";

/**
 * DocumentUploader — Client-Side Validated Drag & Drop (Sprint 2)
 *
 * ETHICAL UX / DATA TRAP MITIGATION:
 * Files are validated ENTIRELY on the client BEFORE any network call.
 * If a file exceeds 15 MB, it is rejected locally with a clear error
 * message that explains why, what the limit is, and what the user can do.
 * No bytes of the rejected file are ever sent to the server.
 *
 * Error handling sequence:
 *  1. dragover  → visual drop zone highlight
 *  2. drop      → call validateFile() synchronously
 *  3. If file.size > MAX_BYTES → set error state, abort — NO fetch()
 *  4. If wrong type            → set error state, abort — NO fetch()
 *  5. If valid                 → set preview state, enable submit
 *
 * WCAG 2.1 AA:
 * - aria-live="assertive" on error region so screen readers announce
 *   rejection immediately without the user needing to navigate to it.
 * - role="alert" on the error box for AT that may not honour aria-live.
 * - The drop zone has role="button" + keyboard activation (Enter/Space).
 */

import { useState, useRef, useCallback, KeyboardEvent, DragEvent } from "react";
import styles from "./DocumentUploader.module.css";
import { uploadDocument } from "../../lib/api";

const MAX_BYTES = 15 * 1024 * 1024; // 15 MB
const MAX_LABEL = "15 MB";
const ALLOWED_TYPES = [
  "application/pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "image/png",
];
const ALLOWED_EXTENSIONS = ".pdf, .docx, .png";

type UploadState =
  | { status: "idle" }
  | { status: "dragover" }
  | { status: "selected"; file: File }
  | { status: "uploading"; file: File }
  | { status: "success"; documentId: string; filename: string }
  | { status: "error"; message: string; hint: string };

function validateFile(
  file: File
): { valid: true } | { valid: false; message: string; hint: string } {
  // Size check — MUST happen before type check so a huge file never triggers
  // any type-specific processing (avoids even reading the MIME type from a 1GB file)
  if (file.size > MAX_BYTES) {
    const sizeMB = (file.size / (1024 * 1024)).toFixed(1);
    return {
      valid: false,
      message: `"${file.name}" is ${sizeMB} MB — above the ${MAX_LABEL} limit.`,
      hint: `To protect your data, this file was not uploaded. Please compress the document or split it into smaller parts below ${MAX_LABEL}.`,
    };
  }

  // Type check
  if (!ALLOWED_TYPES.includes(file.type)) {
    return {
      valid: false,
      message: `"${file.name}" is not a supported file type.`,
      hint: `Only PDF, DOCX, and PNG files are accepted. Please convert your document and try again.`,
    };
  }

  return { valid: true };
}

export interface DocumentUploaderProps {
  onFileSelect?: (file: File) => void;
  onSubmit?: (file: File) => void;
  onCancel?: () => void;
  isUploading?: boolean;
}

export function DocumentUploader({
  onFileSelect,
  onSubmit,
  onCancel,
  isUploading = false,
}: DocumentUploaderProps = {}) {
  const [state, setState] = useState<UploadState>({ status: "idle" });
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback(
    (file: File) => {
      const result = validateFile(file);
      if (!result.valid) {
        setState({ status: "error", message: result.message, hint: result.hint });
        return;
      }
      setState({ status: "selected", file });
      onFileSelect?.(file);
    },
    [onFileSelect]
  );

  const handleDragOver = useCallback((e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setState((s) => (s.status === "dragover" ? s : { status: "dragover" }));
  }, []);

  const handleDragLeave = useCallback((e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setState((s) => (s.status === "dragover" ? { status: "idle" } : s));
  }, []);

  const handleDrop = useCallback(
    (e: DragEvent<HTMLDivElement>) => {
      e.preventDefault();
      e.stopPropagation();
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile]
  );

  const handleInputChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) handleFile(file);
    },
    [handleFile]
  );

  // Keyboard activation for the drop zone (role="button")
  const handleKeyDown = useCallback((e: KeyboardEvent<HTMLDivElement>) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      inputRef.current?.click();
    }
  }, []);

  const reset = useCallback(() => {
    setState({ status: "idle" });
    if (inputRef.current) inputRef.current.value = "";
  }, []);

  const handleUpload = useCallback(async () => {
    if (state.status !== "selected") return;
    const file = state.file;
    setState({ status: "uploading", file });
    try {
      const { documentId } = await uploadDocument(file);
      setState({ status: "success", documentId, filename: file.name });
    } catch (err) {
      setState({
        status: "error",
        message: err instanceof Error ? err.message : "Upload failed.",
        hint: "Please check your network connection and try again.",
      });
    }
  }, [state]);

  const isDragover = state.status === "dragover";
  const hasError = state.status === "error";
  const hasFile = state.status === "selected" || state.status === "uploading";
  const internalIsUploading = state.status === "uploading" || isUploading;
  const isSuccess = state.status === "success";

  const dropzoneClass = [
    styles["uploader-dropzone"],
    isDragover && styles["uploader-dropzone--dragover"],
    hasError && styles["uploader-dropzone--error"],
    (hasFile || isSuccess) && styles["uploader-dropzone--success"],
  ]
    .filter(Boolean)
    .join(" ");

  const errorRegionClass = [
    styles["uploader-error-region"],
    hasError && styles["uploader-error-region--visible"],
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className={styles["uploader-wrapper"]}>
      {/* File input lives OUTSIDE the role="button" to avoid nested-interactive violation */}
      <input
        ref={inputRef}
        id="file-input"
        type="file"
        className={styles["uploader-input-hidden"]}
        accept={ALLOWED_EXTENSIONS}
        aria-hidden="true"
        tabIndex={-1}
        onChange={handleInputChange}
      />
      <div
        id="drop-zone"
        className={dropzoneClass}
        role="button"
        tabIndex={0}
        aria-label={`Drag and drop area. Accepted formats: PDF, DOCX, PNG. Maximum file size: ${MAX_LABEL}. Press Enter or Space to open file browser.`}
        aria-describedby="upload-constraints upload-error-region"
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onKeyDown={handleKeyDown}
        onClick={() => inputRef.current?.click()}
      >
        {!hasFile && !isSuccess && !hasError && (
          <div className={styles["uploader-idle-content"]} aria-hidden={isDragover}>
            <span className={styles["uploader-icon"]} aria-hidden="true">
              {isDragover ? "📂" : "📎"}
            </span>
            <span className={styles["uploader-headline"]}>
              {isDragover ? "Release to upload" : "Drag & Drop PDF / DOCX / PNG"}
            </span>
            <span className={styles["uploader-subline"]}>or click to browse your files</span>
          </div>
        )}

        {state.status === "selected" && (
          <div className={styles["uploader-preview"]} lang="en">
            <span className={styles["uploader-icon"]} aria-hidden="true">
              ✅
            </span>
            <span className={styles["uploader-filename"]}>{state.file.name}</span>
            <span className={styles["uploader-filesize"]}>
              {(state.file.size / (1024 * 1024)).toFixed(2)} MB
            </span>
          </div>
        )}

        {state.status === "uploading" && (
          <div className={styles["uploader-preview"]} lang="en">
            <span className={styles["uploader-icon"]} aria-hidden="true">
              ⏳
            </span>
            <span className={styles["uploader-filename"]}>Uploading {state.file.name}…</span>
            <span className={styles["uploader-filesize"]}>
              {(state.file.size / (1024 * 1024)).toFixed(2)} MB
            </span>
          </div>
        )}

        {state.status === "success" && (
          <div className={styles["uploader-preview"]} lang="en">
            <span className={styles["uploader-icon"]} aria-hidden="true">
              🎉
            </span>
            <span className={styles["uploader-filename"]}>{state.filename}</span>
            <span className={styles["uploader-filesize"]}>
              Upload Successful! ID: {state.documentId}
            </span>
          </div>
        )}
      </div>

      {/* Constraint description — read by screen reader via aria-describedby */}
      <p id="upload-constraints" className={styles["uploader-constraints"]}>
        Accepted formats: PDF, DOCX, PNG · Maximum size: {MAX_LABEL}
      </p>

      {/*
        ERROR REGION
        aria-live="assertive" → announces error IMMEDIATELY to screen readers.
        role="alert"           → fallback for AT that may not honour aria-live.
        The error is shown BEFORE any network call — no data leaves the device.
      */}
      <div
        id="upload-error-region"
        role="alert"
        aria-live="assertive"
        aria-atomic="true"
        className={errorRegionClass}
      >
        {hasError && state.status === "error" && (
          <div className={styles["uploader-error-box"]}>
            <span className={styles["uploader-error-icon"]} aria-hidden="true">
              ⚠️
            </span>
            <div className={styles["uploader-error-text"]}>
              <strong className={styles["uploader-error-title"]}>{state.message}</strong>
              <span className={styles["uploader-error-hint"]}>{state.hint}</span>
            </div>
            <button
              id="btn-dismiss-upload-error"
              type="button"
              className={styles["uploader-error-dismiss"]}
              onClick={reset}
              aria-label="Dismiss error and try again"
            >
              Try again
            </button>
          </div>
        )}
      </div>

      {/* Submit — only enabled after a valid file is selected */}
      {(hasFile || isSuccess) && (
        <div className={styles["uploader-submit-row"]}>
          <button
            id="btn-upload-submit"
            data-testid="btn-upload-submit"
            type="button"
            className={styles["uploader-submit-btn"]}
            aria-label={`Submit ${state.status === "selected" ? state.file.name : ""} for processing`}
            disabled={internalIsUploading}
            onClick={() => state.status === "selected" && onSubmit?.(state.file)}
          >
            {internalIsUploading ? "Processing…" : "Upload for Analysis"}
          </button>
          <button
            id="btn-upload-cancel"
            data-testid="btn-upload-cancel"
            type="button"
            className={styles["uploader-cancel-btn"]}
            onClick={() => {
              reset();
              onCancel?.();
            }}
            disabled={internalIsUploading}
          >
            {isSuccess ? "Close" : "Cancel"}
          </button>
        </div>
      )}
    </div>
  );
}
