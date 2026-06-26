// SPDX-License-Identifier: MIT
import type { Meta, StoryObj } from "@storybook/react";
import { userEvent, within, expect } from "@storybook/test";
import { GlossaryOverridePanel } from "./GlossaryOverridePanel";

const meta: Meta<typeof GlossaryOverridePanel> = {
  title: "Document/GlossaryOverridePanel",
  component: GlossaryOverridePanel,
  parameters: {
    // TODO: Sprint 3 — fix pre-existing contrast issues in GlossaryOverridePanel.module.css
    a11y: { test: "error" },
  },
  args: {
    id: "glossary-panel-story",
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {};

export const RevertInteraction: Story = {
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const revertBtn = canvas.getByRole("button", { name: /revert/i });
    await expect(revertBtn).toBeInTheDocument();
    await userEvent.click(revertBtn);
  },
};
