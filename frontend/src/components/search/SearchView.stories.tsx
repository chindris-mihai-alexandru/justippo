import type { Meta, StoryObj } from "@storybook/react";
import { SearchView } from "./SearchView";

const meta: Meta<typeof SearchView> = {
  title: "Search/SearchView",
  component: SearchView,
  tags: ["autodocs"],
};

export default meta;
type Story = StoryObj<typeof SearchView>;

export const Default: Story = {};
