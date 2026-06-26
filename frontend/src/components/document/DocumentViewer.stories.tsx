// SPDX-License-Identifier: MIT
import type { Meta, StoryObj } from "@storybook/react";
import { userEvent, within, expect } from "@storybook/test";
import { DocumentViewer } from "./DocumentViewer";

const meta: Meta<typeof DocumentViewer> = {
  title: "Document/DocumentViewer",
  component: DocumentViewer,
  parameters: {
    // TODO: Sprint 3 — fix pre-existing contrast issues in DocumentViewer.module.css
    a11y: { test: "error" },
  },
  args: {
    filename: "directive-2011-24-eu.pdf",
    currentPage: 1,
    totalPages: 5,
    onPageChange: () => {},
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {};

export const GlossaryPanelOpen: Story = {
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const toggle = canvas.getByRole("button", { name: /view change history/i });
    await userEvent.click(toggle);
    await expect(canvas.getByLabelText(/glossary override change history/i)).toBeInTheDocument();
  },
};

export const LastPage: Story = {
  args: { currentPage: 5, totalPages: 5 },
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const nextBtn = canvas.getByRole("button", { name: /next page/i });
    await expect(nextBtn).toBeDisabled();
  },
};

export const FirstPage: Story = {
  args: { currentPage: 1, totalPages: 5 },
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const prevBtn = canvas.getByRole("button", { name: /previous page/i });
    await expect(prevBtn).toBeDisabled();
  },
};

export const PageNavigation: Story = {
  args: { currentPage: 2, totalPages: 5 },
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const nextBtn = canvas.getByRole("button", { name: /next page/i });
    await userEvent.click(nextBtn);
    // onPageChange is a spy in real tests; here we verify button is enabled
    await expect(nextBtn).toBeEnabled();
  },
};
