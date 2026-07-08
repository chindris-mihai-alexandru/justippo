// SPDX-License-Identifier: MIT
/**
 * useT — the ONLY import point for translations and language switching.
 *
 * Components import { useT } from "@/hooks/useT" — never directly
 * from @tolgee/react. This is the DRY rule: one hook, one source of
 * truth. If Tolgee's API changes, only this file needs updating.
 *
 * Returns:
 *   t              — translate function (from useTranslate)
 *   changeLanguage — switch active language (from useTolgee)
 *   language       — current active language code (from useTolgee)
 */
import { useTranslate, useTolgee } from "@tolgee/react";

export function useT() {
  const { t } = useTranslate();
  const tolgee = useTolgee(["language"]);
  return {
    t,
    changeLanguage: (lang: string) => tolgee.changeLanguage(lang),
    language: tolgee.getLanguage() ?? "en",
  };
}
