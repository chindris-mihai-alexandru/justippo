"use client";

import { useState, useEffect, useRef } from "react";
import { checkHealth, type DemoFallbackData } from "@/lib/api-generated";

const MAX_RETRIES = 3;
const RETRY_DELAY_MS = 2000;

type HealthStatus = "connecting" | "healthy" | "demo-mode";

interface HealthState {
  readonly status: HealthStatus;
  readonly isDemoMode: boolean;
  readonly fallbackData: DemoFallbackData | null;
}

export function useHealth(): HealthState {
  const [state, setState] = useState<HealthState>({
    status: "connecting",
    isDemoMode: false,
    fallbackData: null,
  });
  const attempted = useRef(false);

  useEffect(() => {
    if (attempted.current) return;
    attempted.current = true;
    let cancelled = false;

    async function check() {
      let retries = 0;
      while (retries < MAX_RETRIES) {
        try {
          await checkHealth();
          if (!cancelled) {
            setState({ status: "healthy", isDemoMode: false, fallbackData: null });
          }
          return;
        } catch {
          // network error or timeout
        }
        retries++;
        if (retries < MAX_RETRIES) {
          await new Promise((r) => setTimeout(r, RETRY_DELAY_MS));
        }
      }

      // All retries exhausted — fetch demo fallback
      let fallback: DemoFallbackData | null = null;
      try {
        const res = await fetch("/demo-fallback.json");
        if (res.ok) {
          fallback = await res.json();
        }
      } catch {
        // fallback fetch also failed — proceed without data
      }

      if (!cancelled) {
        setState({ status: "demo-mode", isDemoMode: true, fallbackData: fallback });
      }
    }

    check();

    return () => {
      cancelled = true;
    };
  }, []);

  return state;
}
