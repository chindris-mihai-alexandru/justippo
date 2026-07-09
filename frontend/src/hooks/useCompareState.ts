"use client";

import { useState, useCallback } from "react";
import { computeDiff, type DiffBlock } from "@/lib/diff";

type CompareStatus = "empty" | "loading" | "success";

interface CompareState {
  readonly status: CompareStatus;
  readonly blocks: readonly DiffBlock[];
  readonly compare: (source: string, target: string) => void;
  readonly reset: () => void;
}

export function useCompareState(): CompareState {
  const [status, setStatus] = useState<CompareStatus>("empty");
  const [blocks, setBlocks] = useState<DiffBlock[]>([]);

  const compare = useCallback((source: string, target: string) => {
    setStatus("loading");
    // computeDiff is synchronous but wrap in microtask for UI responsiveness
    setTimeout(() => {
      const result = computeDiff(source, target);
      setBlocks(result);
      setStatus("success");
    }, 0);
  }, []);

  const reset = useCallback(() => {
    setStatus("empty");
    setBlocks([]);
  }, []);

  return { status, blocks, compare, reset };
}
