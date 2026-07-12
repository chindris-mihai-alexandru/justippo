"use client";

import { GitCompare } from "lucide-react";
import styles from "./CompareView.module.css";
import { useCompareView } from "@/hooks/useCompareView";
import { Badge, Button, Skeleton, SkeletonText } from "@/components/atoms";

interface CompareViewProps {
  readonly className?: string;
}

export function CompareView({ className = "" }: Readonly<CompareViewProps>) {
  const { status, blocks, reset } = useCompareView();

  if (status === "loading") {
    return (
      <div className={`${styles.container} ${className}`}>
        <Skeleton height="1.5rem" width="240px" />
        <div className={styles.diffList} role="status" aria-label="Computing differences">
          {[1, 2, 3].map((i) => (
            <div key={i} className={`${styles.block} ${styles.unchanged}`}>
              <Skeleton height="1rem" width="64px" borderRadius="var(--stitch-radius-sm)" />
              <SkeletonText lines={2} lastLineWidth="65%" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (status === "error") {
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.centerState} role="alert">
          <h1 className={styles.heading}>Compare Documents</h1>
          <p className={styles.stateText}>Comparison failed. Please try again.</p>
          <Button variant="primary" onClick={reset}>
            Try Again
          </Button>
        </div>
      </div>
    );
  }

  if (status === "success" && blocks.length > 0) {
    return (
      <div className={`${styles.container} ${className}`}>
        <h1 className={styles.heading}>Document Comparison</h1>
        <div className={styles.diffList}>
          {blocks.map((block, i) => (
            <div
              key={i}
              className={`${styles.block} ${styles[block.type]}`}
              data-testid="compare-block"
              tabIndex={0}
            >
              <Badge
                variant={
                  block.type === "unchanged"
                    ? "default"
                    : block.type === "added"
                      ? "success"
                      : block.type === "removed"
                        ? "error"
                        : "warning"
                }
                data-testid={`compare-badge-${block.type}`}
              >
                {block.type}
              </Badge>
              <p className={styles.blockText}>{block.sourceText}</p>
              {block.targetText && <p className={styles.targetText}>{block.targetText}</p>}
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className={`${styles.container} ${className}`}>
      <div className={styles.centerState}>
        <h1 className={styles.heading}>Compare Documents</h1>
        <div className={styles.emptyIcon} aria-hidden="true">
          <GitCompare size="1em" strokeWidth={1.5} />
        </div>
        <p className={styles.stateText}>
          No documents selected for comparison. Upload and translate a document first, then return
          here to see a side-by-side diff.
        </p>
      </div>
    </div>
  );
}
