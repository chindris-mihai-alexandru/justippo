"use client";

import { DemoProvider } from "@/context/DemoContext";
import { useHealth } from "@/hooks/useHealth";

interface ConnectingOverlayProps {
  readonly children: React.ReactNode;
}

/**
 * Silent background health check — warms the API on mount and provides demo
 * fallback context. Intentionally renders no visible overlay or connecting copy.
 */
export function ConnectingOverlay({ children }: Readonly<ConnectingOverlayProps>) {
  const { status, isDemoMode, fallbackData, retry } = useHealth();

  return (
    <DemoProvider status={status} isDemoMode={isDemoMode} fallbackData={fallbackData} retry={retry}>
      {children}
    </DemoProvider>
  );
}
