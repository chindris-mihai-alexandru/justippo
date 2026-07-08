// SPDX-License-Identifier: MIT
/**
 * TolgeeClientProvider — client-side Tolgee provider wrapper.
 *
 * Wraps the entire app ONCE in layout.tsx. This is the only place
 * TolgeeProvider is mounted — DRY: no per-component providers.
 */
"use client";

import { TolgeeProvider } from "@tolgee/react";
import { createTolgeeInstance } from "@/lib/tolgee";
import type { ReactNode } from "react";

export function TolgeeClientProvider({ children }: { children: ReactNode }) {
  return (
    <TolgeeProvider
      tolgee={createTolgeeInstance()}
      fallback="Loading\u2026"
    >
      {children}
    </TolgeeProvider>
  );
}
