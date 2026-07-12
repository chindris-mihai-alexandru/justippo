"use client";

import { useState, useEffect, useCallback } from "react";

const AUTH_STORAGE_KEY = "evidenceeu_auth";
const DEMO_EMAIL = "test@test.com";
const DEMO_PASSWORD = "test123";

interface AuthState {
  readonly isAuthenticated: boolean;
  readonly isLoading: boolean;
  readonly login: () => void;
  readonly loginWithCredentials: (email: string, password: string) => boolean;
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

  const loginWithCredentials = useCallback(
    (email: string, password: string): boolean => {
      const normalizedEmail = email.trim().toLowerCase();
      if (normalizedEmail === DEMO_EMAIL && password === DEMO_PASSWORD) {
        login();
        return true;
      }
      return false;
    },
    [login]
  );

  const logout = useCallback(() => {
    setIsAuthenticated(false);
    try {
      localStorage.removeItem(AUTH_STORAGE_KEY);
    } catch {
      // localStorage unavailable
    }
  }, []);

  return { isAuthenticated, isLoading, login, loginWithCredentials, logout };
}
