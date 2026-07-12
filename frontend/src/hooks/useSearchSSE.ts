"use client";

import { useState, useRef, useCallback, useEffect } from "react";
import { API_BASE } from "@/lib/config";
import type { SearchSSEEvent } from "@/lib/api-generated";

export type SSEResult = SearchSSEEvent;

type SearchStatus = "empty" | "loading" | "success" | "error";

interface SearchSSEState {
  readonly results: readonly SSEResult[];
  readonly status: SearchStatus;
  readonly error: string | null;
  readonly retry: () => void;
  readonly search: (query: string) => void;
  readonly reset: () => void;
}

const BACKOFF_MS = [2000, 4000, 8000] as const;
const MAX_RETRIES = 3;

export function useSearchSSE(): SearchSSEState {
  const [results, setResults] = useState<SSEResult[]>([]);
  const [status, setStatus] = useState<SearchStatus>("empty");
  const [error, setError] = useState<string | null>(null);

  const esRef = useRef<EventSource | null>(null);
  const retriesRef = useRef(0);
  const queryRef = useRef("");
  const mountedRef = useRef(true);

  // Cleanup on unmount
  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      esRef.current?.close();
      esRef.current = null;
    };
  }, []);

  const closeConnection = useCallback(() => {
    if (esRef.current) {
      esRef.current.close();
      esRef.current = null;
    }
  }, []);

  const startSearch = useCallback(
    (query: string) => {
      if (!query.trim()) {
        setStatus("empty");
        setResults([]);
        setError(null);
        return;
      }

      closeConnection();
      setStatus("loading");
      setError(null);
      if (retriesRef.current === 0) {
        setResults([]);
      }

      const url = `${API_BASE}/api/v1/search/?q=${encodeURIComponent(query)}&gdpr_consent=demo`;
      const es = new EventSource(url);
      esRef.current = es;

      es.addEventListener("result", (event) => {
        if (!mountedRef.current) return;
        try {
          const data = JSON.parse(event.data) as SSEResult;
          setResults((prev) => [...prev, data]);
          setStatus("success");
        } catch {
          // malformed JSON — skip this event
        }
      });

      es.addEventListener("done", () => {
        if (!mountedRef.current) return;
        closeConnection();
        retriesRef.current = 0;
        // If no results came through, keep success (empty results list rendered)
        setStatus((prev) => (prev === "loading" ? "success" : prev));
      });

      es.addEventListener("error", (event) => {
        // Server-sent error event (application-level)
        if (!mountedRef.current) return;
        closeConnection();
        // Counts against retry budget
        if (retriesRef.current < MAX_RETRIES) {
          const delay = BACKOFF_MS[retriesRef.current] ?? 8000;
          retriesRef.current++;
          setTimeout(() => {
            if (mountedRef.current) {
              startSearch(queryRef.current);
            }
          }, delay);
        } else {
          setStatus("error");
          setError("Search failed after multiple attempts. Please try again.");
          retriesRef.current = 0;
        }
      });

      // Transport-level error (connection drop)
      es.onerror = () => {
        if (!mountedRef.current) return;
        // Only retry if we haven't received "done"
        if (esRef.current?.readyState === EventSource.CLOSED) return;
        closeConnection();

        if (retriesRef.current < MAX_RETRIES) {
          const delay = BACKOFF_MS[retriesRef.current] ?? 8000;
          retriesRef.current++;
          setError("Search is temporarily unavailable — retrying…");
          setTimeout(() => {
            if (mountedRef.current) {
              startSearch(queryRef.current);
            }
          }, delay);
        } else {
          setStatus("error");
          setError("Search is temporarily unavailable — please try again.");
          retriesRef.current = 0;
        }
      };
    },
    [closeConnection]
  );

  const search = useCallback(
    (query: string) => {
      queryRef.current = query;
      retriesRef.current = 0;
      startSearch(query);
    },
    [startSearch]
  );

  const retry = useCallback(() => {
    if (queryRef.current) {
      retriesRef.current = 0;
      startSearch(queryRef.current);
    }
  }, [startSearch]);

  const reset = useCallback(() => {
    closeConnection();
    setResults([]);
    setStatus("empty");
    setError(null);
    retriesRef.current = 0;
    queryRef.current = "";
  }, [closeConnection]);

  return { results, status, error, retry, search, reset };
}
