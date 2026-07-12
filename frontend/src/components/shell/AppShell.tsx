"use client";

import { usePathname } from "next/navigation";
import { AnonymousLayout, AuthenticatedLayout } from "@/components/layouts";
import { OfflineBanner } from "@/components/system";
import { shouldUseAnonymousLayout } from "@/lib/anonymous-routes";
import { useAuth } from "@/context/AuthContext";
import { useOfflineMode } from "@/context/OfflineModeContext";

interface AppShellProps {
  readonly children: React.ReactNode;
}

export function AppShell({ children }: Readonly<AppShellProps>) {
  const pathname = usePathname();
  const { isAuthenticated } = useAuth();
  const { isOfflineMode } = useOfflineMode();

  const content = (
    <>
      {isOfflineMode && <OfflineBanner />}
      {children}
    </>
  );

  if (shouldUseAnonymousLayout(pathname, isAuthenticated)) {
    return <AnonymousLayout>{content}</AnonymousLayout>;
  }

  return <AuthenticatedLayout>{content}</AuthenticatedLayout>;
}
