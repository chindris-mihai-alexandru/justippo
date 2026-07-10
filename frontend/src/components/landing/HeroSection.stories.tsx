import type { Meta, StoryObj } from "@storybook/react";
import { HeroSection } from "./HeroSection";

const meta: Meta<typeof HeroSection> = {
  title: "Landing/HeroSection",
  component: HeroSection,
  tags: ["autodocs"],
};

export default meta;
type Story = StoryObj<typeof HeroSection>;

export const Healthy: Story = {
  args: {
    headline: "Cross-border documents, understood.",
    subheadline: "Upload, translate, search.",
    status: "healthy",
  },
};
export const Connecting: Story = {
  args: { headline: "EvidenceEU", subheadline: "Loading...", status: "connecting" },
};
export const DemoMode: Story = {
  args: { headline: "EvidenceEU", subheadline: "Backend offline.", status: "demo-mode" },
};
