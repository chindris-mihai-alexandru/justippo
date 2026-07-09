"use client";

import { useState, useEffect, useRef } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "https://evidence-eu-worker.mc146.workers.dev";
const HEALTH_URL = `${API_BASE}/api/v1/health/`;
const MAX_RETRIES = 3;
const RETRY_DELAY_MS = 2000;

interface HealthState {
  readonly status: "connecting" | "healthy" | "demo-mode";
  readonly isDemoMode: boolean;
}

export function useHealth(): HealthState {
  const [state, setState] = useState<HealthState>({
    status: "connecting",
    isDemoMode: false,
  });
  const attempted = useRef(false);

  useEffect(() => {
    if (attempted.current) return;
    attempted.current = true;

    let retries = 0;

    async function check() {
      while (retries < MAX_RETRIES) {
        try {
          const res = await fetch(HEALTH_URL, { signal: AbortSignal.timeout(5000) });
          if (res.ok) {
            setState({ status: "healthy", isDemoMode: false });
            return;
          }
        } catch {
          // network error or timeout
        }
        retries++;
        if (retries < MAX_RETRIES) {
          await new Promise((r) => setTimeout(r, RETRY_DELAY_MS));
        }
      }
      setState({ status: "demo-mode", isDemoMode: true });
    }

    check();
  }, []);

  return state;
}
