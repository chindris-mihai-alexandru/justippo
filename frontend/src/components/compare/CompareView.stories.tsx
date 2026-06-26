// SPDX-License-Identifier: MIT
import type { Meta, StoryObj } from "@storybook/react";
import { DocumentComparison } from "./DocumentComparison";
import type { DiffBlock } from "./DocumentComparison";

const meta: Meta<typeof DocumentComparison> = {
  title: "Compare/CompareView",
  component: DocumentComparison,
  parameters: {
    a11y: { test: "error" },
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

const identicalBlocks: DiffBlock[] = [
  { type: "unchanged", sourceText: "EU Residence Permit Application Form" },
  { type: "unchanged", sourceText: "Name: John Doe" },
  { type: "unchanged", sourceText: "Nationality: German" },
];

const differentBlocks: DiffBlock[] = [
  { type: "unchanged", sourceText: "EU Residence Permit Application Form" },
  {
    type: "modified",
    sourceText: "Name: John Doe",
    targetText: "Name: Johann Doe",
  },
  { type: "unchanged", sourceText: "Nationality: German" },
  {
    type: "added",
    sourceText: "Date of birth: 15.03.1990",
    targetText: "Date of birth: 15.03.1990",
  },
];

const loadingBlocks: DiffBlock[] = [];

export const TwoIdenticalDocs: Story = {
  args: {
    sourceTitle: "residence-permit-en.pdf",
    targetTitle: "residence-permit-en-copy.pdf",
    sourceLanguage: "en",
    targetLanguage: "en",
    blocks: identicalBlocks,
    defaultMode: "side-by-side",
  },
};

export const TwoDifferentDocs: Story = {
  args: {
    sourceTitle: "antrag-de.pdf",
    targetTitle: "demande-fr.pdf",
    sourceLanguage: "de",
    targetLanguage: "fr",
    blocks: differentBlocks,
    defaultMode: "side-by-side",
  },
};

export const LoadingState: Story = {
  args: {
    sourceTitle: "Loading…",
    targetTitle: "Loading…",
    sourceLanguage: "en",
    targetLanguage: "de",
    blocks: loadingBlocks,
    defaultMode: "side-by-side",
  },
};

export const ErrorState: Story = {
  args: {
    sourceTitle: "document-1.pdf (failed)",
    targetTitle: "document-2.pdf (failed)",
    sourceLanguage: "en",
    targetLanguage: "de",
    blocks: [
      {
        type: "removed",
        sourceText: "Error: Document could not be loaded. Please try uploading again.",
      },
    ],
    defaultMode: "side-by-side",
  },
};
