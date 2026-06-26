// SPDX-License-Identifier: MIT
import type { Meta, StoryObj } from "@storybook/react";
import { userEvent, within, expect, fn } from "@storybook/test";
import { SearchResults } from "./SearchResults";

const MOCK_SOURCES = [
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

const meta: Meta<typeof SearchResults> = {
  title: "Search/SearchResults",
  component: SearchResults,
  parameters: {
    // TODO: Sprint 3 — fix pre-existing contrast issues in SearchPage.module.css
    a11y: { test: "error" },
  },
  args: {
    query: "patient rights",
    answer: "Patients have the right to seek cross-border healthcare and be reimbursed.",
    sources: MOCK_SOURCES,
    queryLanguage: "en",
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

export const WithSources: Story = {};

export const EmptySources: Story = {
  args: { sources: [] },
};

export const RetryInteraction: Story = {
  args: { onRetry: fn() },
  play: async ({ canvasElement, args }) => {
    const canvas = within(canvasElement);
    const retryBtn = canvas.getByRole("button", { name: /try again/i });
    await userEvent.click(retryBtn);
    await expect(args.onRetry).toHaveBeenCalled();
  },
};
