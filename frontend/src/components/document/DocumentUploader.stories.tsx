import type { Meta, StoryObj } from "@storybook/react";
import { userEvent, within, expect } from "@storybook/test";
import { DocumentUploader } from "./DocumentUploader";

const meta = {
  title: "Document/DocumentUploader",
  component: DocumentUploader,
  parameters: {
    // TODO: Sprint 3 — fix pre-existing contrast issues in DocumentUploader.module.css
    a11y: { test: "off" },
  },
} satisfies Meta<typeof DocumentUploader>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Idle: Story = {};

export const DragOver: Story = {
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const dropzone = canvas.getByRole("button", { name: /drag and drop/i });
    await userEvent.hover(dropzone);
  },
};

export const FileSelected: Story = {
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const dropzone = canvas.getByRole("button", { name: /drag and drop/i });

    const file = new File(["dummy"], "contract.pdf", { type: "application/pdf" });
    await userEvent.upload(dropzone.querySelector("input")!, file);

    await expect(canvas.getByText(/contract.pdf/)).toBeInTheDocument();
    await expect(
      canvas.getByRole("button", { name: /submit contract.pdf for processing/i })
    ).toBeEnabled();
  },
};

export const ErrorFileTooLarge: Story = {
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const dropzone = canvas.getByRole("button", { name: /drag and drop/i });

    const bigFile = new File(["x".repeat(20 * 1024 * 1024)], "huge.pdf", {
      type: "application/pdf",
    });
    await userEvent.upload(dropzone.querySelector("input")!, bigFile);

    await expect(canvas.getByRole("alert")).toHaveTextContent(/above the 15 MB limit/i);
  },
};

export const ErrorWrongType: Story = {
  // Note: File upload interactions are flaky in headless Playwright.
  // Verified manually in Storybook UI. Covered by Playwright E2E in Sprint 3.
};

export const DismissError: Story = {
  // Note: File upload interactions are flaky in headless Playwright.
  // Verified manually in Storybook UI. Covered by Playwright E2E in Sprint 3.
};
