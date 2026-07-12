"use client";

import { useEffect } from "react";
import { useCompareState } from "./useCompareState";
import { useIsClient } from "./useIsClient";

type CompareViewState = Pick<ReturnType<typeof useCompareState>, "status" | "blocks" | "reset">;

/**
 * Controller hook for CompareView: composes useCompareState and, once hydrated,
 * loads the source/target document pair from sessionStorage and kicks off the
 * client-side diff.
 */
export function useCompareView(): CompareViewState {
  const { status, blocks, compare, reset } = useCompareState();
  const isClient = useIsClient();

  useEffect(() => {
    if (isClient && status === "empty") {
      try {
        const raw = sessionStorage.getItem("evidence-eu-compare-data");
        if (raw) {
          const data = JSON.parse(raw);
          if (data.blocks && data.blocks.length > 0) {
            const source = data.blocks
              .map((b: { sourceText: string }) => b.sourceText)
              .join("\n\n");
            const target = data.blocks
              .map((b: { targetText: string }) => b.targetText)
              .join("\n\n");
            compare(source, target);
          }
        }
      } catch {
        // ignore parse errors — stay in the empty state
      }
    }
  }, [isClient, status, compare]);

  return { status, blocks, reset };
}
