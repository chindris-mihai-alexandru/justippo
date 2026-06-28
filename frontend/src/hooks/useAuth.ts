"use client";
// SPDX-License-Identifier: MIT

import { useState, useEffect, useCallback } from "react";

export interface AuthSession {
  userId: string;
  displayName: string;
  homeserver: string;
  accessToken: string;
  loggedInAt: number;
}

const AUTH_STORAGE_KEY = "evidence-eu-auth-session";
const AUTH_EVENT_TYPE = "evidence-eu-auth-change";

export function useAuth() {
  // Initialize as null to prevent hydration mismatch
  const [session, setSession] = useState<AuthSession | null>(null);
  const [isInitialized, setIsInitialized] = useState(false);

  // Sync state from sessionStorage
  const syncSession = useCallback(() => {
    try {
      const stored = sessionStorage.getItem(AUTH_STORAGE_KEY);
      if (stored) {
        setSession(JSON.parse(stored));
      } else {
        setSession(null);
      }
    } catch {
      setSession(null);
    }
    setIsInitialized(true);
  }, []);

  // Initial read and event listener setup
  useEffect(() => {
    syncSession();

    // Listen for our custom auth event (same window)
    window.addEventListener(AUTH_EVENT_TYPE, syncSession);
    
    // Listen for cross-tab storage events (different window, same origin)
    // Note: sessionStorage is per-tab, but we include this for robustness
    // if future requirements change to localStorage.
    window.addEventListener("storage", (e) => {
      if (e.key === AUTH_STORAGE_KEY) {
        syncSession();
      }
    });

    return () => {
      window.removeEventListener(AUTH_EVENT_TYPE, syncSession);
      window.removeEventListener("storage", syncSession); // Clean up both
    };
  }, [syncSession]);

  const login = useCallback((newSession: AuthSession) => {
    sessionStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(newSession));
    setSession(newSession);
    window.dispatchEvent(new Event(AUTH_EVENT_TYPE));
  }, []);

  const logout = useCallback(() => {
    sessionStorage.removeItem(AUTH_STORAGE_KEY);
    setSession(null);
    window.dispatchEvent(new Event(AUTH_EVENT_TYPE));
  }, []);

  return {
    session,
    isAuthenticated: !!session,
    isInitialized,
    login,
    logout,
  };
}
