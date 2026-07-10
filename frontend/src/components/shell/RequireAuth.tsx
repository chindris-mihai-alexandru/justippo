"use client";

import { useState } from "react";
import { useAuth } from "@/context/AuthContext";
import { MatrixLoginModal } from "@/components/matrix-login";

interface RequireAuthProps {
  readonly children: React.ReactNode;
  readonly fallback?: React.ReactNode;
}

export function RequireAuth({ children, fallback }: Readonly<RequireAuthProps>) {
  const { isAuthenticated, isLoading, login } = useAuth();
  const [showLogin, setShowLogin] = useState(false);

  if (isLoading) {
    return null;
  }

  if (!isAuthenticated) {
    if (fallback) {
      return <>{fallback}</>;
    }
    // Show Matrix login modal instead of redirecting
    return (
      <>
        <MatrixLoginModal isOpen={true} onClose={() => setShowLogin(false)} />
      </>
    );
  }

  return <>{children}</>;
}
