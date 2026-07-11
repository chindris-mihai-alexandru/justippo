"use client";

import { createContext, useContext, useMemo } from "react";
import type { DemoFallbackData } from "@/lib/api-generated";

type HealthStatus = "connecting" | "healthy" | "demo-mode" | "error";

interface DemoContextValue {
  readonly status: HealthStatus;
  readonly isDemoMode: boolean;
  readonly fallbackData: DemoFallbackData | null;
  readonly retry: () => void;
}

const DemoContext = createContext<DemoContextValue>({
  status: "connecting",
  isDemoMode: false,
  fallbackData: null,
  retry: () => {},
});

interface DemoProviderProps {
  readonly children: React.ReactNode;
  readonly status: HealthStatus;
  readonly isDemoMode: boolean;
  readonly fallbackData: DemoFallbackData | null;
  readonly retry: () => void;
}

export function DemoProvider({
  children,
  status,
  isDemoMode,
  fallbackData,
  retry,
}: Readonly<DemoProviderProps>) {
  const value = useMemo(
    () => ({ status, isDemoMode, fallbackData, retry }),
    [status, isDemoMode, fallbackData, retry]
  );
  return <DemoContext.Provider value={value}>{children}</DemoContext.Provider>;
}

export function useDemo(): DemoContextValue {
  return useContext(DemoContext);
}
