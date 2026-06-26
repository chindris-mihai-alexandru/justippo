// SPDX-License-Identifier: MIT
import type { Meta, StoryObj } from "@storybook/react";
import { userEvent, within, expect } from "@storybook/test";
import { DocumentComparison } from "./DocumentComparison";

const MOCK_BLOCKS = [
  { type: "unchanged" as const, sourceText: "Member States shall ensure reimbursement." },
  {
    type: "modified" as const,
    sourceText: "The costs shall be refunded.",
    targetText: "The costs shall be reimbursed.",
  },
  {
    type: "added" as const,
    sourceText: "New paragraph on digital health records.",
    targetText: "Neuer Absatz über digitale Gesundheitsakten.",
  },
  {
    type: "removed" as const,
    sourceText: "Outdated fee schedule from 2010.",
    targetText: "Veraltetes Gebührenverzeichnis von 2010.",
  },
  { type: "unchanged" as const, sourceText: "Article 8 — Prescription rules." },
];

const meta: Meta<typeof DocumentComparison> = {
  title: "Compare/DocumentComparison",
  component: DocumentComparison,
  parameters: {
    a11y: { test: "error" },
  },
  args: {
    sourceTitle: "Directive 2011/24/EU (EN)",
    targetTitle: "Richtlinie 2011/24/EU (DE)",
    sourceLanguage: "en",
    targetLanguage: "de",
    blocks: MOCK_BLOCKS,
    defaultMode: "side-by-side",
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

export const SideBySide: Story = {};

export const InlineMode: Story = {
  args: { defaultMode: "inline" },
};

export const SourceOnly: Story = {
  args: { defaultMode: "source-only" },
};

export const TabSwitching: Story = {
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const inlineTab = canvas.getByRole("tab", { name: /inline/i });
    await userEvent.click(inlineTab);
    await expect(inlineTab).toHaveAttribute("aria-selected", "true");

    const sourceTab = canvas.getByRole("tab", { name: /source only/i });
    await userEvent.click(sourceTab);
    await expect(sourceTab).toHaveAttribute("aria-selected", "true");
  },
};

export const ExpandModifiedBlock: Story = {
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const expandBtn = canvas.getAllByRole("button", { name: /show source/i })[0];
    await userEvent.click(expandBtn);
    await expect(expandBtn).toHaveAttribute("aria-expanded", "true");
    await expect(canvas.getByRole("region", { name: /original source text/i })).toBeInTheDocument();
  },
};
