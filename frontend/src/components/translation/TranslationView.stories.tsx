import type { Meta, StoryObj } from "@storybook/react";
import { TranslationView } from "./TranslationView";

const meta: Meta<typeof TranslationView> = {
  title: "Translation/TranslationView",
  component: TranslationView,
  tags: ["autodocs"],
};

export default meta;
type Story = StoryObj<typeof TranslationView>;

export const Default: Story = {};
