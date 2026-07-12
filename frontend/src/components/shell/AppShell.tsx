"use client";

import { usePathname } from "next/navigation";
import { AnonymousLayout, AuthenticatedLayout } from "@/components/layouts";
import { shouldUseAnonymousLayout } from "@/lib/anonymous-routes";
import { useAuth } from "@/context/AuthContext";

interface AppShellProps {
  readonly children: React.ReactNode;
}

export function AppShell({ children }: Readonly<AppShellProps>) {
  const pathname = usePathname();
  const { isAuthenticated } = useAuth();

  if (shouldUseAnonymousLayout(pathname, isAuthenticated)) {
    return <AnonymousLayout>{children}</AnonymousLayout>;
  }

  return <AuthenticatedLayout>{children}</AuthenticatedLayout>;
}
