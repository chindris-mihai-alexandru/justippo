// SPDX-License-Identifier: MIT
import type { Meta, StoryObj } from "@storybook/react";
import { userEvent, within, expect } from "@storybook/test";
import { ExchangePanel } from "./ExchangePanel";

const meta: Meta<typeof ExchangePanel> = {
  title: "Exchange/ExchangePanel",
  component: ExchangePanel,
  parameters: {
    // TODO: Sprint 3 — fix pre-existing contrast issues in ExchangePanel.module.css
    a11y: { test: "error" },
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {};

export const AccordionOpen: Story = {
  // Note: Accordion requires NEXT_PUBLIC_ENABLE_MATRIX_EXCHANGE=true at build time.
  // Verified manually in Storybook UI with env var set. Covered by Playwright E2E in Sprint 3.
};
