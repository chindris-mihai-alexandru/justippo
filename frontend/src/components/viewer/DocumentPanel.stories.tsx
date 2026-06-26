// SPDX-License-Identifier: MIT

import type { Meta, StoryObj } from "@storybook/react";
import { DocumentPanel } from "./DocumentPanel";

const meta: Meta<typeof DocumentPanel> = {
  title: "Viewer/DocumentPanel",
  component: DocumentPanel,
  parameters: {
    a11y: { test: "error" },
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {
  args: {
    content:
      "This is the original English document content. It contains legal text about EU residence permits and cross-border documentation requirements.",
    language: "en",
    label: "Original document in EN",
    testId: "story-panel-en",
  },
};

export const GermanTranslation: Story = {
  args: {
    content:
      "Dies ist der übersetzte deutsche Dokumentinhalt. Er enthält Rechtstexte über EU-Aufenthaltstitel und grenzüberschreitende Dokumentationsanforderungen. Umlaute: ä ö ü ß.",
    language: "de",
    label: "Translated document in DE",
    testId: "story-panel-de",
  },
};

export const FrenchTranslation: Story = {
  args: {
    content:
      "Ceci est le contenu du document français traduit. Il contient des textes juridiques sur les titres de séjour UE et les exigences de documentation transfrontalière. Accents: é è ê ë.",
    language: "fr",
    label: "Translated document in FR",
    testId: "story-panel-fr",
  },
};

export const Loading: Story = {
  args: {
    content: "",
    language: "de",
    isLoading: true,
    label: "Loading translation…",
    testId: "story-panel-loading",
  },
};

export const EmptyState: Story = {
  args: {
    content: "",
    language: "en",
    label: "Original document in EN",
    testId: "story-panel-empty",
  },
};
