"use client";

import { DemoProvider } from "@/context/DemoContext";
import { useHealth } from "@/hooks/useHealth";

interface DemoProviderWrapperProps {
  readonly children: React.ReactNode;
}

export function DemoProviderWrapper({ children }: Readonly<DemoProviderWrapperProps>) {
  const { status, isDemoMode, fallbackData } = useHealth();

  if (status === "connecting") {
    return null;
  }

  return (
    <DemoProvider status={status} isDemoMode={isDemoMode} fallbackData={fallbackData}>
      {children}
    </DemoProvider>
  );
}
