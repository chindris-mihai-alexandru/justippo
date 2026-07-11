// SPDX-License-Identifier: MIT
/**
 * TolgeeClientProvider — client-side Tolgee provider wrapper.
 *
 * Wraps the entire app ONCE in layout.tsx. This is the only place
 * TolgeeProvider is mounted — DRY: no per-component providers.
 *
 * useMemo: prevents creating a new Tolgee instance on every render.
 */
"use client";

import { TolgeeProvider } from "@tolgee/react";
import { createTolgeeInstance, staticData, tolgeeConfig } from "@/lib/tolgee";
import type { ReactNode } from "react";
import { useMemo } from "react";

export function TolgeeClientProvider({ children }: { children: ReactNode }) {
  const tolgee = useMemo(() => createTolgeeInstance(), []);

  return (
    <TolgeeProvider
      tolgee={tolgee}
      fallback="Loading\u2026"
      ssr={{ language: tolgeeConfig.defaultLanguage, staticData }}
    >
      {children}
    </TolgeeProvider>
  );
}
