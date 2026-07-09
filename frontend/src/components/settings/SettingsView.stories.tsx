import type { Meta, StoryObj } from "@storybook/react";
import { SettingsView } from "./SettingsView";

const meta: Meta<typeof SettingsView> = {
  title: "Settings/SettingsView",
  component: SettingsView,
  tags: ["autodocs"],
};

export default meta;
type Story = StoryObj<typeof SettingsView>;

export const Default: Story = {};
