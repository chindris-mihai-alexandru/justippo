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
import { Tolgee, FormatSimple, type TolgeeStaticDataProp } from "@tolgee/web";

/**
 * Build-time translation bundle. Shared by both the Tolgee instance init
 * (live-CDN fallback) and the TolgeeProvider `ssr` prop (initial server
 * render — eliminates the "Loading…" flash). DRY: defined once.
 */
export const staticData: TolgeeStaticDataProp = {
  en: JSON.parse(JSON.stringify(en)),
  de: JSON.parse(JSON.stringify(de)),
  fr: JSON.parse(JSON.stringify(fr)),
};

const apiKey = process.env.NEXT_PUBLIC_TOLGEE_API_KEY ?? "";
const apiUrl = process.env.NEXT_PUBLIC_TOLGEE_API_URL ?? "https://app.tolgee.io";

export const tolgeeConfig = {
  apiKey,
  apiUrl,
  defaultLanguage: "en",
  availableLanguages: ["en", "de", "fr"],
  fallbackLanguage: "en",
};

export function createTolgeeInstance() {
  return Tolgee()
    .use(FormatSimple())
    .init({
      ...tolgeeConfig,
      // staticData = build-time fallback. BackendFetch (auto-included from
      // @tolgee/web) fetches live translations from Tolgee CDN using apiKey.
      // If CDN is down, these committed JSON files serve as fallback.
      staticData,
    });
}
