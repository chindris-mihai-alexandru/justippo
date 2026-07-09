"use client";

import { useAuth } from "@/context/AuthContext";

interface RequireAuthProps {
  readonly children: React.ReactNode;
  readonly fallback?: React.ReactNode;
}

export function RequireAuth({ children, fallback }: Readonly<RequireAuthProps>) {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return null;
  }

  if (!isAuthenticated) {
    if (fallback) {
      return <>{fallback}</>;
    }
    // Redirect to landing page for anonymous users
    if (typeof window !== "undefined") {
      window.location.href = "/";
    }
    return null;
  }

  return <>{children}</>;
}
