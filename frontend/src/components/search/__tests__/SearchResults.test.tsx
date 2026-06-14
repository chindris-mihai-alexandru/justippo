/**
 * SearchResults.test.tsx — Vitest unit tests (GitHub Issue #35)
 *
 * Covers:
 * - Renders query and answer correctly
 * - Renders sources list with title, excerpt, and language badge
 * - Shows empty-state when sources array is empty
 * - Shows retry button when onRetry prop is provided
 * - Calls onRetry callback when retry button is clicked
 * - Source title links open in _blank with noopener
 * - Language badges are rendered in uppercase
 */

import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import "@testing-library/jest-dom";
import { SearchResults, type Source } from "../../search/SearchResults";

const MOCK_SOURCES: Source[] = [
  {
    title: "Directive 2011/24/EU",
    url: "https://eur-lex.europa.eu/eli/dir/2011/24",
    excerpt: "Cross-border healthcare directive establishing patient rights.",
    language: "en",
  },
  {
    title: "Richtlinie 2011/24/EU",
    url: "https://eur-lex.europa.eu/eli/dir/2011/24/de",
    excerpt: "Grenzüberschreitende Gesundheitsversorgung.",
    language: "de",
  },
];

describe("SearchResults", () => {
  // ── Answer block ────────────────────────────────────────────────────────

  it("renders the query in the results header", () => {
    render(
      <SearchResults
        query="patient rights"
        answer="Patients have the right..."
        sources={MOCK_SOURCES}
        queryLanguage="en"
      />
    );
    // Use getAllByText since "patient rights" may appear in multiple elements (title + strong)
    const matches = screen.getAllByText(/patient rights/i);
    expect(matches.length).toBeGreaterThanOrEqual(1);
  });

  it("renders the answer text", () => {
    render(
      <SearchResults
        query="patient rights"
        answer="Patients have the right to seek cross-border healthcare."
        sources={MOCK_SOURCES}
        queryLanguage="en"
      />
    );
    expect(
      screen.getByText(/Patients have the right to seek cross-border healthcare/i)
    ).toBeInTheDocument();
  });

  it("renders the query language badge in uppercase", () => {
    render(
      <SearchResults
        query="patient rights"
        answer="Answer"
        sources={MOCK_SOURCES}
        queryLanguage="en"
      />
    );
    // Multiple EN elements exist (header badge + source badge) — use getAllByText
    const enElements = screen.getAllByText("EN");
    expect(enElements.length).toBeGreaterThanOrEqual(1);
  });

  // ── Sources list ────────────────────────────────────────────────────────

  it("renders all source titles", () => {
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={MOCK_SOURCES}
        queryLanguage="en"
      />
    );
    expect(screen.getByText("Directive 2011/24/EU")).toBeInTheDocument();
    expect(screen.getByText("Richtlinie 2011/24/EU")).toBeInTheDocument();
  });

  it("renders source language badges in uppercase", () => {
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={MOCK_SOURCES}
        queryLanguage="en"
      />
    );
    // EN badge in header + source badge
    const enBadges = screen.getAllByText("EN");
    expect(enBadges.length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText("DE")).toBeInTheDocument();
  });

  it("renders source excerpt text", () => {
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={MOCK_SOURCES}
        queryLanguage="en"
      />
    );
    expect(
      screen.getByText(/Cross-border healthcare directive/i)
    ).toBeInTheDocument();
  });

  it("renders source links with target=_blank and noopener", () => {
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={MOCK_SOURCES}
        queryLanguage="en"
      />
    );
    const link = screen.getByRole("link", { name: /Directive 2011\/24\/EU/i });
    expect(link).toHaveAttribute("target", "_blank");
    expect(link).toHaveAttribute("rel", "noopener noreferrer");
    expect(link).toHaveAttribute("href", MOCK_SOURCES[0].url);
  });

  // ── Empty state ─────────────────────────────────────────────────────────

  it("shows empty state when sources array is empty", () => {
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={[]}
        queryLanguage="en"
      />
    );
    expect(screen.getByText(/No sources returned/i)).toBeInTheDocument();
  });

  it("does NOT show sources list when sources is empty", () => {
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={[]}
        queryLanguage="en"
      />
    );
    expect(screen.queryByText(/Sources \(/i)).not.toBeInTheDocument();
  });

  // ── Retry button ────────────────────────────────────────────────────────

  it("shows retry button when onRetry is provided", () => {
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={MOCK_SOURCES}
        queryLanguage="en"
        onRetry={vi.fn()}
      />
    );
    expect(screen.getByRole("button", { name: /try again/i })).toBeInTheDocument();
  });

  it("calls onRetry when retry button is clicked", () => {
    const onRetry = vi.fn();
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={MOCK_SOURCES}
        queryLanguage="en"
        onRetry={onRetry}
      />
    );
    fireEvent.click(screen.getByRole("button", { name: /try again/i }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  it("does NOT show retry button when onRetry is not provided", () => {
    render(
      <SearchResults
        query="q"
        answer="a"
        sources={MOCK_SOURCES}
        queryLanguage="en"
      />
    );
    expect(screen.queryByRole("button", { name: /try again/i })).not.toBeInTheDocument();
  });
});
