import type { Preview } from "@storybook/react";

import "../src/app/globals.css";
import "../src/app/tokens.css";

const preview: Preview = {
  parameters: {
    a11y: {
      // WCAG 2.1 AA — violations fail CI when run via test-runner
      test: "error",
    },
    controls: {
      matchers: {
        color: /(background|color)$/i,
        date: /Date$/i,
      },
    },
  },
};

export default preview;
