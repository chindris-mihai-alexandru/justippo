// SPDX-License-Identifier: MIT
/**
 * tolgee-server — server-side translation helper for App Router
 * Server Components.
 *
 * Server Components use getTranslate() instead of useT() because
 * they can't use hooks. This returns a `t` function for the request locale.
 *
 * DRY: shares tolgeeConfig from tolgee.ts — no duplicated config.
 */
import { Tolgee, FormatSimple } from "@tolgee/web";
import { tolgeeConfig } from "@/lib/tolgee";

import en from "@/locales/en.json";
import de from "@/locales/de.json";
import fr from "@/locales/fr.json";

const staticData: Record<string, Record<string, string>> = { en, de, fr };

export function getTranslate(locale: string = "en") {
  const safeLocale =
    tolgeeConfig.availableLanguages.includes(locale)
      ? locale
      : tolgeeConfig.fallbackLanguage;

  const instance = Tolgee()
    .use(FormatSimple())
    .init({
      ...tolgeeConfig,
      language: safeLocale,
      staticData: {
        [safeLocale]: staticData[safeLocale] ?? staticData.en,
      },
    });

  return instance.t.bind(instance);
}
