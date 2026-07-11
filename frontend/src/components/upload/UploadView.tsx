"use client";

import styles from "./UploadView.module.css";
import { useUploadState } from "@/hooks/useUploadState";
import { useDragAndDrop } from "@/hooks/useDragAndDrop";
import { Button, Spinner, Badge, Skeleton } from "@/components/atoms";
import { useRef, useState, useCallback } from "react";

const MAX_SIZE_BYTES = 15 * 1024 * 1024;
const ALLOWED_TYPES = [
  "application/pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "image/png",
  "image/jpeg",
];

interface UploadViewProps {
  readonly className?: string;
}

export function UploadView({ className = "" }: Readonly<UploadViewProps>) {
  const { status, result, error, upload, reset } = useUploadState();
  const {
    isDragging,
    file,
    onDragEnter,
    onDragLeave,
    onDragOver,
    onDrop,
    onFileSelect,
    clearFile,
  } = useDragAndDrop();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const langRef = useRef<HTMLSelectElement>(null);
  const [fileError, setFileError] = useState<string | null>(null);

  const validateFile = useCallback((f: File): string | null => {
    if (f.size > MAX_SIZE_BYTES) {
      return `File size is ${Math.round(f.size / 1024 / 1024)} MB, which is above the 15 MB limit.`;
    }
    if (!ALLOWED_TYPES.includes(f.type)) {
      return `"${f.name}" is not a supported file type. Please upload PDF, DOCX, PNG, or JPEG.`;
    }
    return null;
  }, []);

  const handleFileSelect = useCallback(
    (f: File) => {
      const err = validateFile(f);
      setFileError(err);
      if (!err) {
        onFileSelect(f);
      }
    },
    [validateFile, onFileSelect]
  );

  const handleUpload = () => {
    if (file) {
      upload(file, langRef.current?.value ?? "de");
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0];
    if (selected) handleFileSelect(selected);
  };

  const handleDrop = (e: React.DragEvent) => {
    onDrop(e);
    const dropped = e.dataTransfer.files[0];
    if (dropped) handleFileSelect(dropped);
  };

  if (status === "loading") {
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.centerState} role="status" aria-label="Uploading document">
          <div className={styles.successHeader}>
            <Skeleton height="1.5rem" width="200px" />
            <Skeleton height="1.5rem" width="80px" borderRadius="var(--stitch-radius-sm)" />
          </div>
          <div className={styles.tableSkeleton}>
            {[1, 2, 3].map((row) => (
              <div key={row} className={styles.tableRowSkeleton}>
                <Skeleton height="0.875rem" width="40px" />
                <Skeleton height="0.875rem" width="50px" />
                <Skeleton height="0.875rem" width="60%" />
              </div>
            ))}
          </div>
          <Spinner size="md" aria-label="Processing" />
          <p className={styles.stateText}>Uploading and extracting text…</p>
        </div>
      </div>
    );
  }

  if (status === "error") {
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.centerState} role="alert">
          <p className={styles.errorText} data-testid="upload-error">
            {error}
          </p>
          <Button variant="primary" onClick={reset}>
            Try Again
          </Button>
        </div>
      </div>
    );
  }

  if (status === "success" && result) {
    const avgConfidence =
      result.pages.length > 0
        ? result.pages.reduce((sum, p) => sum + (p.confidence ?? 0), 0) / result.pages.length
        : 0;
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.successHeader}>
          <h2 className={styles.heading}>Document Processed</h2>
          <Badge variant={avgConfidence >= 0.7 ? "success" : "warning"}>
            Quality: {Math.round(avgConfidence * 100)}%
          </Badge>
        </div>
        {avgConfidence < 0.7 && (
          <p className={styles.warningText}>Low scan quality — results may be inaccurate.</p>
        )}
        <table className={styles.pagesTable}>
          <thead>
            <tr>
              <th>Page</th>
              <th>Confidence</th>
              <th>Text Preview</th>
            </tr>
          </thead>
          <tbody>
            {result.pages.map((page) => (
              <tr key={page.page}>
                <td>{page.page}</td>
                <td>{page.confidence != null ? `${Math.round(page.confidence * 100)}%` : "—"}</td>
                <td className={styles.textPreview}>{page.text.slice(0, 120)}…</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className={styles.actions}>
          <Button variant="primary" onClick={reset}>
            Upload Another
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className={`${styles.container} ${className}`}>
      <div
        className={`${styles.dropzone} ${isDragging ? styles.dragging : ""}`}
        data-testid="upload-dropzone"
        onDragEnter={onDragEnter}
        onDragLeave={onDragLeave}
        onDragOver={onDragOver}
        onDrop={handleDrop}
      >
        <p className={styles.dropText}>{file ? file.name : "Drag & drop your document here"}</p>
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.png,.jpg,.jpeg"
          className={styles.hiddenInput}
          onChange={handleFileChange}
          aria-label="Select file"
        />
        <Button variant="ghost" onClick={() => fileInputRef.current?.click()}>
          Browse files
        </Button>
        <p className={styles.hint}>PDF, DOCX, PNG · Max 15 MB</p>
      </div>
      {fileError && (
        <p className={styles.errorText} data-testid="upload-error">
          {fileError}
        </p>
      )}
      {file && !fileError && (
        <div className={styles.fileActions}>
          <label className={styles.langLabel}>
            Target language:
            <select
              ref={langRef}
              className={styles.langSelect}
              data-testid="upload-lang-select"
              defaultValue="de"
            >
              <option value="en">English</option>
              <option value="de">German</option>
              <option value="fr">French</option>
            </select>
          </label>
          <Button variant="primary" onClick={handleUpload}>
            Upload for Analysis
          </Button>
          <Button variant="ghost" onClick={clearFile}>
            Cancel
          </Button>
        </div>
      )}
    </div>
  );
}
