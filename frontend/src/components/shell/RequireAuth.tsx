"use client";

import { useAuth } from "@/context/AuthContext";
import { MatrixLoginModal } from "@/components/matrix-login";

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
    // Auth is required here, so the modal cannot be dismissed — successful
    // login flips isAuthenticated and unmounts it.
    return <MatrixLoginModal isOpen={true} onClose={() => undefined} />;
  }

  return <>{children}</>;
}
