"use client";

/**
 * MOBILE_GAP: This PKCE flow uses window.location for redirect.
 * Mobile requires expo-auth-session. See ADR-019 and
 * docs/mobile/mobile-compat.md for the adaptation plan.
 */


import { useState, useEffect, useCallback } from "react";
import { API_BASE, MATRIX_AUTH_PREVIEW_ENABLED } from "@/lib/config";

const AUTH_STORAGE_KEY = "evidenceeu_auth";
const AUTH_RETURN_PATH_KEY = "evidenceeu_auth_return_path";
const DEMO_EMAIL = "test@test.com";
const DEMO_PASSWORD = "test123";

interface AuthState {
  readonly isAuthenticated: boolean;
  readonly isLoading: boolean;
  readonly isMatrixAuthEnabled: boolean;
  readonly login: () => void;
  readonly loginWithCredentials: (email: string, password: string, returnPath?: string) => boolean;
  readonly logout: () => void;
}

export function useAuthState(): AuthState {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (MATRIX_AUTH_PREVIEW_ENABLED) {
      const controller = new AbortController();
      void fetch(`${API_BASE}/api/v1/auth/matrix/session`, {
        credentials: "include",
        signal: controller.signal,
      })
        .then((response) => (response.ok ? response.json() : { authenticated: false }))
        .then((session: { authenticated?: boolean }) => {
          if (controller.signal.aborted) return;
          const authenticated = session.authenticated === true;
          setIsAuthenticated(authenticated);
          if (authenticated) {
            try {
              const returnPath = sessionStorage.getItem(AUTH_RETURN_PATH_KEY);
              sessionStorage.removeItem(AUTH_RETURN_PATH_KEY);
              if (
                returnPath?.startsWith("/") &&
                !returnPath.startsWith("//") &&
                !returnPath.includes("\\") &&
                returnPath !== window.location.pathname
              ) {
                window.location.replace(returnPath);
              }
            } catch {
              // sessionStorage unavailable; the backend dashboard redirect remains valid.
            }
          }
        })
        .catch(() => {
          if (!controller.signal.aborted) setIsAuthenticated(false);
        })
        .finally(() => {
          if (!controller.signal.aborted) setIsLoading(false);
        });
      return () => controller.abort();
    }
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
    (email: string, password: string, returnPath = "/dashboard"): boolean => {
      if (MATRIX_AUTH_PREVIEW_ENABLED) {
        if (
          returnPath.startsWith("/") &&
          !returnPath.startsWith("//") &&
          !returnPath.includes("\\")
        ) {
          try {
            sessionStorage.setItem(AUTH_RETURN_PATH_KEY, returnPath);
          } catch {
            // sessionStorage unavailable; the backend dashboard redirect remains valid.
          }
        }
        window.location.assign(`${API_BASE}/api/v1/auth/matrix/login`);
        return true;
      }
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
    if (MATRIX_AUTH_PREVIEW_ENABLED) {
      void fetch(`${API_BASE}/api/v1/auth/matrix/logout`, {
        method: "POST",
        credentials: "include",
        headers: { "X-GDPR-Consent": "auth-session" },
      });
      return;
    }
    try {
      localStorage.removeItem(AUTH_STORAGE_KEY);
    } catch {
      // localStorage unavailable
    }
  }, []);

  return {
    isAuthenticated,
    isLoading,
    isMatrixAuthEnabled: MATRIX_AUTH_PREVIEW_ENABLED,
    login,
    loginWithCredentials,
    logout,
  };
}
