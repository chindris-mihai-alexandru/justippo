"use client";

import { useMemo } from "react";
import type { FormEvent } from "react";
import { useAuth } from "@/context/AuthContext";
import { SEARCH_SAMPLE_RESULTS } from "@/data/mockData";
import { useSearchView } from "./useSearchView";
import type { SSEResult } from "./useSearchSSE";

export type SearchPageState = "loading" | "success" | "error" | "empty";

interface UseSearchPageOptions {
  readonly forcedState?: SearchPageState;
}

interface UseSearchPageResult {
  readonly viewState: SearchPageState;
  readonly corpusLabel: string;
  readonly isAuthenticated: boolean;
  readonly searchPlaceholder: string;
  readonly emptyText: string;
  readonly emptyHintSuffix: string | null;
  readonly results: readonly SSEResult[];
  readonly error: string | null;
  readonly retry: () => void;
  readonly query: string;
  readonly setQuery: (value: string) => void;
  readonly handleSubmit: (e: FormEvent<HTMLFormElement>) => void;
}

const EMPTY_ERROR = "Search is temporarily unavailable — please try again.";

export function useSearchPage({
  forcedState,
}: Readonly<UseSearchPageOptions> = {}): UseSearchPageResult {
  const { isAuthenticated } = useAuth();
  const live = useSearchView();

  const corpusLabel = isAuthenticated
    ? "Personal documents + public corpus"
    : "Public corpus — EUR-Lex";

  const searchPlaceholder = isAuthenticated
    ? "Search your documents…"
    : "Search EU legal documents…";

  const emptyText = isAuthenticated
    ? "Search across your uploaded documents and the public EU corpus."
    : "Search public EU legal documents from EUR-Lex and official sources.";

  const emptyHintSuffix = isAuthenticated
    ? null
    : "to include your uploaded documents in search results.";

  return useMemo(() => {
    if (!forcedState) {
      return {
        viewState: live.status,
        corpusLabel,
        isAuthenticated,
        searchPlaceholder,
        emptyText,
        emptyHintSuffix,
        results: live.results,
        error: live.error,
        retry: live.retry,
        query: live.query,
        setQuery: live.setQuery,
        handleSubmit: live.handleSubmit,
      };
    }

    const noop = () => {};
    const noopSubmit = (e: FormEvent<HTMLFormElement>) => e.preventDefault();

    switch (forcedState) {
      case "loading":
        return {
          viewState: "loading" as const,
          corpusLabel,
          isAuthenticated,
          searchPlaceholder,
          emptyText,
          emptyHintSuffix,
          results: [],
          error: null,
          retry: noop,
          query: "residence permit extension",
          setQuery: noop,
          handleSubmit: noopSubmit,
        };
      case "error":
        return {
          viewState: "error" as const,
          corpusLabel,
          isAuthenticated,
          searchPlaceholder,
          emptyText,
          emptyHintSuffix,
          results: [],
          error: EMPTY_ERROR,
          retry: noop,
          query: "residence permit",
          setQuery: noop,
          handleSubmit: noopSubmit,
        };
      case "success":
        return {
          viewState: "success" as const,
          corpusLabel,
          isAuthenticated,
          searchPlaceholder,
          emptyText,
          emptyHintSuffix,
          results: SEARCH_SAMPLE_RESULTS,
          error: null,
          retry: noop,
          query: "residence permit extension Germany",
          setQuery: noop,
          handleSubmit: noopSubmit,
        };
      case "empty":
      default:
        return {
          viewState: "empty" as const,
          corpusLabel,
          isAuthenticated,
          searchPlaceholder,
          emptyText,
          emptyHintSuffix,
          results: [],
          error: null,
          retry: noop,
          query: "",
          setQuery: noop,
          handleSubmit: noopSubmit,
        };
    }
  }, [
    forcedState,
    corpusLabel,
    isAuthenticated,
    searchPlaceholder,
    emptyText,
    emptyHintSuffix,
    live,
  ]);
}
