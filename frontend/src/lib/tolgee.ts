// SPDX-License-Identifier: MIT
/**
 * Tolgee instance — DRY singleton.
 *
 * Architecture: staticData (build-time JSON) as fallback + BackendFetch
 * (automatic CDN) for live translation updates without redeploying.
 * If Tolgee CDN is unreachable, staticData serves the committed translations.
 *
 * The DRY principle: this file is the ONLY place where Tolgee is configured.
 * Every component imports useT() from @/hooks/useT — never @tolgee/react directly.
 */
import { Tolgee, DevTools, FormatSimple } from "@tolgee/web";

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
    .use(DevTools())
    .use(FormatSimple())
    .init({
      ...tolgeeConfig,
      // staticData = build-time fallback. BackendFetch (auto-included from
      // @tolgee/web) fetches live translations from Tolgee CDN using apiKey.
      // If CDN is down, these committed JSON files serve as fallback.
      staticData: {
        en: () => import("../locales/en.json"),
        de: () => import("../locales/de.json"),
        fr: () => import("../locales/fr.json"),
      },
    });
}
