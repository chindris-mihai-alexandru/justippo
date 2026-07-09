"use client";

import { useState, useEffect, useCallback } from "react";

const AUTH_STORAGE_KEY = "evidenceeu_auth";

interface AuthState {
  readonly isAuthenticated: boolean;
  readonly isLoading: boolean;
  readonly login: () => void;
  readonly logout: () => void;
}

export function useAuthState(): AuthState {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    try {
      const stored = localStorage.getItem(AUTH_STORAGE_KEY);
      if (stored === "true") {
        setIsAuthenticated(true);
      }
    } catch {
      // localStorage unavailable (SSR or privacy mode)
    }
    setIsLoading(false);
  }, []);

  const login = useCallback(() => {
    setIsAuthenticated(true);
    try {
      localStorage.setItem(AUTH_STORAGE_KEY, "true");
    } catch {
      // localStorage unavailable
    }
  }, []);

  const logout = useCallback(() => {
    setIsAuthenticated(false);
    try {
      localStorage.removeItem(AUTH_STORAGE_KEY);
    } catch {
      // localStorage unavailable
    }
  }, []);

  return { isAuthenticated, isLoading, login, logout };
}
