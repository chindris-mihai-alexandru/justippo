"use client";

import styles from "./CompareView.module.css";
import { useCompareState } from "@/hooks/useCompareState";
import { Badge } from "@/components/atoms";

interface CompareViewProps {
  readonly className?: string;
}

export function CompareView({ className = "" }: Readonly<CompareViewProps>) {
  const { status, blocks } = useCompareState();

  if (status === "loading") {
    return (
      <div className={`${styles.container} ${className}`}>
        <p className={styles.stateText} role="status">Computing differences…</p>
      </div>
    );
  }

  if (status === "success" && blocks.length > 0) {
    return (
      <div className={`${styles.container} ${className}`}>
        <h1 className={styles.heading}>Document Comparison</h1>
        <div className={styles.diffList}>
          {blocks.map((block, i) => (
            <div key={i} className={`${styles.block} ${styles[block.type]}`}>
              <Badge variant={block.type === "unchanged" ? "default" : block.type === "added" ? "success" : block.type === "removed" ? "error" : "warning"}>
                {block.type}
              </Badge>
              <p className={styles.blockText}>{block.sourceText}</p>
              {block.targetText && (
                <p className={styles.targetText}>{block.targetText}</p>
              )}
            </div>
          ))}
        </div>
      </div>
    );
  }

  // Empty state
  return (
    <div className={`${styles.container} ${className}`}>
      <div className={styles.centerState}>
        <h1 className={styles.heading}>Compare Documents</h1>
        <p className={styles.stateText}>
          No documents selected for comparison. Upload and translate a document first.
        </p>
      </div>
    </div>
  );
}
