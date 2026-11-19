// Runs on Bun runtime for speed, Vitest for features.
// Invoked as: bun run test (→ vitest run).
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import { resolve } from "path";
import { createRequire } from "module";

const require = createRequire(import.meta.url);

export default defineConfig({
  plugins: [
    react({
      jsxImportSource: "react",
    }) as any,
  ],
  test: {
    environment: "jsdom",
    globals: false,
    setupFiles: ["./src/test-setup.ts"],
    include: ["src/**/*.{test,spec}.{ts,tsx}"],
    coverage: {
      provider: "v8",
      reporter: ["text", "text-summary", "lcov"],
      include: ["src/hooks/**/*.{ts,tsx}"],
      thresholds: {
        lines: 80,
        functions: 80,
        statements: 80,
        branches: 70,
      },
    },
  },
  resolve: {
    alias: {
      "@": resolve(__dirname, "./src"),
      // Next 14's peer range predates React 19, so bun nests react@18 under
      // node_modules/next (and lucide-react <0.469 likewise). Next's own
      // webpack build aliases react to the app's copy for client bundles;
      // mirror that here so vitest renders a SINGLE React copy — mixed
      // 18/19 elements crash react-dom 19 ("older version of React").
      "react/jsx-dev-runtime": require.resolve("react/jsx-dev-runtime"),
      "react/jsx-runtime": require.resolve("react/jsx-runtime"),
      react: require.resolve("react"),
      "react-dom": require.resolve("react-dom"),
    },
  },
});
