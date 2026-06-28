"use client";
// SPDX-License-Identifier: MIT

import React from "react";
import { useAuth } from "./useAuth";
import { MatrixLoginModal } from "@/components/ui/MatrixLoginModal";

export function useAuthGuard(pathname: string) {
  const { isAuthenticated, isInitialized } = useAuth();

  // Wait for hydration to avoid flashing the modal if the user is already logged in
  if (!isInitialized) {
    return { isAuthenticated: false, authGate: null };
  }

  return {
    isAuthenticated,
    authGate: !isAuthenticated ? <MatrixLoginModal redirectTo={pathname} /> : null,
  };
}
