// SPDX-License-Identifier: MIT
import type { Meta, StoryObj } from "@storybook/react";
import { userEvent, within, expect, fn } from "@storybook/test";
import { SearchBar } from "./SearchBar";

const meta: Meta<typeof SearchBar> = {
  title: "Search/SearchBar",
  component: SearchBar,
  parameters: {
    a11y: { test: "error" },
  },
  args: {
    onSubmit: fn(),
    initialQuery: "",
    initialLanguage: "auto",
    isLoading: false,
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

export const Idle: Story = {};

export const WithQuery: Story = {
  args: { initialQuery: "patient rights directive" },
};

export const Loading: Story = {
  args: { isLoading: true, initialQuery: "directive 2011" },
};

export const SubmitQuery: Story = {
  play: async ({ canvasElement, args }) => {
    const canvas = within(canvasElement);
    const input = canvas.getByRole("searchbox");
    await userEvent.clear(input);
    await userEvent.type(input, "cross-border healthcare");
    await userEvent.click(canvas.getByRole("button", { name: /search/i }));
    await expect(args.onSubmit).toHaveBeenCalledWith("cross-border healthcare", "auto");
  },
};

export const ChangeLanguage: Story = {
  play: async ({ canvasElement, args }) => {
    const canvas = within(canvasElement);
    const select = canvas.getByLabelText(/select language/i);
    await userEvent.selectOptions(select, "de");
    await userEvent.type(canvas.getByRole("searchbox"), "test");
    await userEvent.click(canvas.getByRole("button", { name: /search/i }));
    await expect(args.onSubmit).toHaveBeenCalledWith("test", "de");
  },
};

export const DisabledWhenEmpty: Story = {
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const btn = canvas.getByRole("button", { name: /search/i });
    await expect(btn).toBeDisabled();
  },
};
