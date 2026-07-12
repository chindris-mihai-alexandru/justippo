"use client";

import { useEffect, useState, type FormEvent } from "react";
import { useSearchParams } from "next/navigation";
import { useSearchSSE } from "./useSearchSSE";
import { useIsClient } from "./useIsClient";

type SearchSSE = ReturnType<typeof useSearchSSE>;

interface SearchViewState {
  readonly results: SearchSSE["results"];
  readonly status: SearchSSE["status"];
  readonly error: SearchSSE["error"];
  readonly retry: SearchSSE["retry"];
  readonly query: string;
  readonly setQuery: (value: string) => void;
  readonly handleSubmit: (e: FormEvent<HTMLFormElement>) => void;
}

/**
 * Controller hook for SearchView: composes useSearchSSE, seeds the query from
 * the `?q=` URL param after hydration, and exposes the submit handler.
 */
export function useSearchView(): SearchViewState {
  const { results, status, error, retry, search } = useSearchSSE();
  const searchParams = useSearchParams();
  const isClient = useIsClient();
  const [query, setQuery] = useState("");

  useEffect(() => {
    if (isClient) {
      const q = searchParams.get("q");
      if (q) {
        setQuery(q);
        search(q);
      }
    }
  }, [isClient, searchParams, search]);

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (query.trim()) {
      search(query);
    }
  };

  return { results, status, error, retry, query, setQuery, handleSubmit };
}
