import type { Meta, StoryObj } from "@storybook/react";
import { ChatView } from "./ChatView";

const meta: Meta<typeof ChatView> = {
  title: "Chat/ChatView",
  component: ChatView,
  tags: ["autodocs"],
};

export default meta;
type Story = StoryObj<typeof ChatView>;

export const Default: Story = {};
