"use client";

import styles from "./UploadView.module.css";
import { useUploadState } from "@/hooks/useUploadState";
import { useDragAndDrop } from "@/hooks/useDragAndDrop";
import { Button, Spinner, Badge } from "@/components/atoms";
import { useRef } from "react";

interface UploadViewProps {
  readonly className?: string;
}

export function UploadView({ className = "" }: Readonly<UploadViewProps>) {
  const { status, result, error, upload, reset } = useUploadState();
  const { isDragging, file, onDragEnter, onDragLeave, onDragOver, onDrop, onFileSelect, clearFile } = useDragAndDrop();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const langRef = useRef<HTMLSelectElement>(null);

  const handleUpload = () => {
    if (file) {
      upload(file, langRef.current?.value ?? "de");
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0];
    if (selected) onFileSelect(selected);
  };

  if (status === "loading") {
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.centerState} role="status">
          <Spinner size="lg" aria-label="Uploading document" />
          <p className={styles.stateText}>Uploading and extracting text…</p>
        </div>
      </div>
    );
  }

  if (status === "error") {
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.centerState} role="alert">
          <p className={styles.errorText}>{error}</p>
          <Button variant="primary" onClick={reset}>Try Again</Button>
        </div>
      </div>
    );
  }

  if (status === "success" && result) {
    const avgConfidence = result.pages.reduce((sum, p) => sum + (p.confidence ?? 0), 0) / result.pages.length;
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
          <Button variant="primary" onClick={reset}>Upload Another</Button>
        </div>
      </div>
    );
  }

  // Empty state — dropzone
  return (
    <div className={`${styles.container} ${className}`}>
      <div
        className={`${styles.dropzone} ${isDragging ? styles.dragging : ""}`}
        onDragEnter={onDragEnter}
        onDragLeave={onDragLeave}
        onDragOver={onDragOver}
        onDrop={onDrop}
      >
        <p className={styles.dropText}>
          {file ? file.name : "Drag & drop your document here"}
        </p>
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
      {file && (
        <div className={styles.fileActions}>
          <label className={styles.langLabel}>
            Target language:
            <select ref={langRef} className={styles.langSelect} defaultValue="de">
              <option value="en">English</option>
              <option value="de">German</option>
              <option value="fr">French</option>
            </select>
          </label>
          <Button variant="primary" onClick={handleUpload}>Upload for Analysis</Button>
          <Button variant="ghost" onClick={clearFile}>Cancel</Button>
        </div>
      )}
    </div>
  );
}
