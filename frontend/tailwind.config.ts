import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Stitch Material Design Color Roles (mapped from tokens.css)
        primary: "var(--stitch-primary)",
        "on-primary": "var(--stitch-on-primary)",
        "primary-container": "var(--stitch-primary-container)",
        "on-primary-container": "var(--stitch-on-primary-container)",
        "primary-fixed": "var(--stitch-primary-fixed)",
        "primary-fixed-dim": "var(--stitch-primary-fixed-dim)",
        "inverse-primary": "var(--stitch-inverse-primary)",

        secondary: "var(--stitch-secondary)",
        "on-secondary": "var(--stitch-on-secondary)",
        "secondary-container": "var(--stitch-secondary-container)",
        "on-secondary-container": "var(--stitch-on-secondary-container)",
        "secondary-fixed": "var(--stitch-secondary-fixed)",
        "secondary-fixed-dim": "var(--stitch-secondary-fixed-dim)",

        tertiary: "var(--stitch-tertiary)",
        "on-tertiary": "var(--stitch-on-tertiary)",
        "tertiary-container": "var(--stitch-tertiary-container)",
        "on-tertiary-container": "var(--stitch-on-tertiary-container)",
        "tertiary-fixed": "var(--stitch-tertiary-fixed)",
        "tertiary-fixed-dim": "var(--stitch-tertiary-fixed-dim)",

        error: "var(--stitch-error)",
        "on-error": "var(--stitch-on-error)",
        "error-container": "var(--stitch-error-container)",
        "on-error-container": "var(--stitch-on-error-container)",

        warning: "var(--stitch-warning)",
        success: "var(--stitch-success)",

        surface: "var(--stitch-surface)",
        "surface-dim": "var(--stitch-surface-dim)",
        "surface-bright": "var(--stitch-surface-bright)",
        "surface-container-lowest": "var(--stitch-surface-container-lowest)",
        "surface-container-low": "var(--stitch-surface-container-low)",
        "surface-container": "var(--stitch-surface-container)",
        "surface-container-high": "var(--stitch-surface-container-high)",
        "surface-container-highest": "var(--stitch-surface-container-highest)",
        "surface-variant": "var(--stitch-surface-variant)",
        "surface-tint": "var(--stitch-surface-tint)",
        "on-surface": "var(--stitch-on-surface)",
        "on-surface-variant": "var(--stitch-on-surface-variant)",
        "inverse-surface": "var(--stitch-inverse-surface)",
        "inverse-on-surface": "var(--stitch-inverse-on-surface)",

        outline: "var(--stitch-outline)",
        "outline-variant": "var(--stitch-outline-variant)",
        "border-subtle": "var(--stitch-border-subtle)",
        focus: "var(--stitch-focus)",

        // Original brand colors (kept for backwards compatibility)
        "eu-blue-100": "var(--eu-blue-100)",
        "eu-blue-700": "var(--eu-blue-700)",
        "eu-blue-900": "var(--eu-blue-900)",
      },
      fontFamily: {
        sans: ["-apple-system", "BlinkMacSystemFont", "Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Courier New", "monospace"],
      },
      spacing: {
        "stitch-unit": "var(--stitch-unit)",
        "stitch-xs": "var(--stitch-spacing-xs)",
        "stitch-sm": "var(--stitch-spacing-sm)",
        "stitch-md": "var(--stitch-spacing-md)",
        "stitch-lg": "var(--stitch-spacing-lg)",
        "stitch-xl": "var(--stitch-spacing-xl)",
      },
      maxWidth: {
        "container-max": "var(--stitch-container-max)",
      },
      fontSize: {
        "headline-xl": ["2.25rem", { lineHeight: "2.75rem", fontWeight: "700" }],
        "headline-lg": ["1.5rem", { lineHeight: "2rem", fontWeight: "700" }],
        "headline-md": ["1.1875rem", { lineHeight: "1.75rem", fontWeight: "700" }],
        "body-lg": ["1.1875rem", { lineHeight: "1.75rem", fontWeight: "400" }],
        "body-md": ["1rem", { lineHeight: "1.5rem", fontWeight: "400" }],
        "label-md": ["1rem", { lineHeight: "1.5rem", fontWeight: "700" }],
        "label-sm": ["0.875rem", { lineHeight: "1.25rem", fontWeight: "400" }],
        code: ["0.875rem", { lineHeight: "1.25rem", fontWeight: "400" }],
      },
      borderRadius: {
        stitch: "var(--stitch-radius)",
        "stitch-lg": "var(--stitch-radius-lg)",
        "stitch-xl": "var(--stitch-radius-xl)",
        "stitch-full": "var(--stitch-radius-full)",
      },
    },
  },
  plugins: [require("@tailwindcss/typography")],
};

export default config;
