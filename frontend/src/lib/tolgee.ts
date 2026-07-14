// SPDX-License-Identifier: MIT
/**
 * Tolgee instance — DRY singleton.
 *
 * staticData is bundled at build time (imported JSON objects), so translations
 * are available synchronously on first render — eliminating the "Loading…"
 * flash from the TolgeeProvider fallback. For a small, fixed MVP locale set
 * (en/de/fr) bundling all three is negligible (~13 KB raw) and is the
 * Tolgee-recommended approach for making translations available for initial render.
 *
 * The DRY principle: this file is the ONLY place where Tolgee is configured.
 * Every component imports useT() from @/hooks/useT — never @tolgee/react directly.
 */
import en from "../locales/en.json";
import de from "../locales/de.json";
import fr from "../locales/fr.json";
import { Tolgee, DevTools, FormatSimple, type TolgeeStaticDataProp } from "@tolgee/web";

/**
 * Build-time translation bundle. Shared by both the Tolgee instance init and
 * the TolgeeProvider `ssr` prop (initial server render — eliminates the
 * "Loading…" flash). DRY: defined once.
 */
export const staticData: TolgeeStaticDataProp = {
  en,
  de,
  fr,
};

const baseTolgeeConfig = {
  defaultLanguage: "en",
  availableLanguages: ["en", "de", "fr"],
  fallbackLanguage: "en",
};

interface TolgeeEnvironment {
  readonly nodeEnv: string;
  readonly apiKey?: string;
  readonly apiUrl?: string;
}

/**
 * Live Tolgee access is a development-only editing aid. Production uses the
 * committed locale bundle so first render is deterministic and no platform
 * API key or translation request is exposed to the browser.
 */
export function buildTolgeeConfig({
  nodeEnv,
  apiKey,
  apiUrl = "https://app.tolgee.io",
}: TolgeeEnvironment) {
  if (nodeEnv === "production" || !apiKey) {
    return baseTolgeeConfig;
  }

  return { ...baseTolgeeConfig, apiKey, apiUrl };
}

const tolgeeEnvironment: TolgeeEnvironment =
  process.env.NODE_ENV === "production"
    ? { nodeEnv: "production" }
    : {
        nodeEnv: process.env.NODE_ENV,
        apiKey: process.env.NEXT_PUBLIC_TOLGEE_API_KEY,
        apiUrl: process.env.NEXT_PUBLIC_TOLGEE_API_URL,
      };

export const tolgeeConfig = buildTolgeeConfig(tolgeeEnvironment);

export function createTolgeeInstance() {
  const tolgee = Tolgee().use(FormatSimple());

  if (tolgeeEnvironment.nodeEnv !== "production" && tolgeeEnvironment.apiKey) {
    tolgee.use(DevTools());
  }

  return tolgee.init({
    ...tolgeeConfig,
    staticData,
  });
}
