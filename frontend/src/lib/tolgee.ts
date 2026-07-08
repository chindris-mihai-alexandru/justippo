// SPDX-License-Identifier: MIT
/**
 * Tolgee instance — DRY singleton.
 *
 * One config used by both server (createServerInstance) and client (TolgeeNextProvider).
 * Build-time static JSON import — no CDN fetch at runtime
 * (compatible with static export + Cloudflare Pages).
 *
 * The DRY principle: this file is the ONLY place where Tolgee is configured.
 * Every component imports useT() from @/hooks/useT — never @tolgee/react directly.
 */
import { Tolgee, FormatSimple } from "@tolgee/web";

const apiKey = process.env.NEXT_PUBLIC_TOLGEE_API_KEY ?? "";
const apiUrl =
  process.env.NEXT_PUBLIC_TOLGEE_API_URL ?? "https://app.tolgee.io";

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
      staticData: {
        en: () => import("../locales/en.json"),
        de: () => import("../locales/de.json"),
        fr: () => import("../locales/fr.json"),
      },
    });
}
