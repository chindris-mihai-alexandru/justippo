"use client";

import { createContext, useContext, useMemo } from "react";
import type { DemoFallbackData } from "@/lib/api-generated";

type HealthStatus = "connecting" | "healthy" | "demo-mode";

interface DemoContextValue {
  readonly status: HealthStatus;
  readonly isDemoMode: boolean;
  readonly fallbackData: DemoFallbackData | null;
}

const DemoContext = createContext<DemoContextValue>({
  status: "connecting",
  isDemoMode: false,
  fallbackData: null,
});

interface DemoProviderProps {
  readonly children: React.ReactNode;
  readonly status: HealthStatus;
  readonly isDemoMode: boolean;
  readonly fallbackData: DemoFallbackData | null;
}

export function DemoProvider({
  children,
  status,
  isDemoMode,
  fallbackData,
}: Readonly<DemoProviderProps>) {
  const value = useMemo(
    () => ({ status, isDemoMode, fallbackData }),
    [status, isDemoMode, fallbackData],
  );
  return <DemoContext.Provider value={value}>{children}</DemoContext.Provider>;
}

export function useDemo(): DemoContextValue {
  return useContext(DemoContext);
}
