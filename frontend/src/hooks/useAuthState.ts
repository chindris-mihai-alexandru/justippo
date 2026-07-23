"use client";

/**
 * MOBILE_GAP: This PKCE flow uses window.location for redirect.
 * Mobile requires expo-auth-session. See ADR-019 and
 * docs/mobile/mobile-compat.md for the adaptation plan.
 */

import { useState, useEffect, useCallback } from "react";
import { API_BASE, MATRIX_AUTH_PREVIEW_ENABLED } from "@/lib/config";
import { DEMO_EMAIL, DEMO_PASSWORD } from "@evidenceeu/shared";

const AUTH_STORAGE_KEY = "evidenceeu_auth";
const AUTH_RETURN_PATH_KEY = "evidenceeu_auth_return_path";
const SESSION_CACHE_KEY = "evidenceeu_session_v1";
const AUTH_COOKIE_NAME = "evidenceeu_auth_token";
const AUTH_CHANNEL_NAME = "evidenceeu_auth";
const CACHE_TTL_MS = 5 * 60 * 1000;

let _authChannel: BroadcastChannel | null = null;
function getAuthChannel(): BroadcastChannel | null {
  if (typeof BroadcastChannel === "undefined") return null;
  if (!_authChannel) {
    try {
      _authChannel = new BroadcastChannel(AUTH_CHANNEL_NAME);
    } catch {
      return null;
    }
  }
  return _authChannel;
}

interface CachedSession {
  readonly authenticated: boolean;
}

function getCachedSession(): CachedSession | null {
  try {
    const raw = sessionStorage.getItem(SESSION_CACHE_KEY);
    if (!raw) return null;
    const { session, expiresAt } = JSON.parse(raw);
    if (Date.now() > expiresAt) {
      sessionStorage.removeItem(SESSION_CACHE_KEY);
      return null;
    }
    return session as CachedSession;
  } catch {
    return null;
  }
}

function setCachedSession(session: CachedSession): void {
  try {
    sessionStorage.setItem(
      SESSION_CACHE_KEY,
      JSON.stringify({ session, expiresAt: Date.now() + CACHE_TTL_MS })
    );
  } catch {
    // sessionStorage unavailable
  }
}

function clearCachedSession(): void {
  try {
    sessionStorage.removeItem(SESSION_CACHE_KEY);
  } catch {
    // sessionStorage unavailable
  }
}

function setAuthCookie(): void {
  try {
    document.cookie = `${AUTH_COOKIE_NAME}=true; path=/; max-age=31536000; SameSite=Lax`;
  } catch {
    // cookies unavailable
  }
}

function clearAuthCookie(): void {
  try {
    document.cookie = `${AUTH_COOKIE_NAME}=; path=/; max-age=0; SameSite=Lax`;
  } catch {
    // cookies unavailable
  }
}

interface AuthState {
  readonly isAuthenticated: boolean;
  readonly isLoading: boolean;
  readonly isMatrixAuthEnabled: boolean;
  readonly login: () => void;
  readonly loginWithCredentials: (email: string, password: string, returnPath?: string) => boolean;
  readonly logout: () => void;
}

export function useAuthState(): AuthState {
  // Initial render must be deterministic across server and client to avoid a
  // hydration mismatch: sessionStorage is unavailable during SSR but populated
  // on the client's first render. Start unauthenticated/loading, then hydrate
  // the cached session in the effect below (post-hydration, client-only).
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const cached = getCachedSession();
    if (cached) {
      setIsAuthenticated(cached.authenticated);
      setIsLoading(false);
      return;
    }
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
            setCachedSession(session as CachedSession);
            setAuthCookie();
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
          } else {
            clearCachedSession();
            clearAuthCookie();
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
      const authenticated = stored === "true";
      setIsAuthenticated(authenticated);
      if (authenticated) {
        setCachedSession({ authenticated: true });
        setAuthCookie();
      } else {
        clearCachedSession();
        clearAuthCookie();
      }
    } catch {
      // localStorage unavailable (SSR or privacy mode)
    }
    setIsLoading(false);
  }, []);

  useEffect(() => {
    const channel = getAuthChannel();
    const handler = (event: MessageEvent<{ type: string }>) => {
      if (event.data?.type === "logout") {
        setIsAuthenticated(false);
        clearCachedSession();
        clearAuthCookie();
        try {
          localStorage.removeItem(AUTH_STORAGE_KEY);
        } catch {
          // localStorage unavailable
        }
      }
    };
    channel?.addEventListener("message", handler);
    return () => channel?.removeEventListener("message", handler);
  }, []);

  const login = useCallback(() => {
    setIsAuthenticated(true);
    setCachedSession({ authenticated: true });
    setAuthCookie();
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
    clearCachedSession();
    clearAuthCookie();
    getAuthChannel()?.postMessage({ type: "logout" });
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
