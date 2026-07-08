// SPDX-License-Identifier: MIT
/**
 * useT — the ONLY import point for translations.
 *
 * Components import { useT } from "@/hooks/useT" — never directly
 * from @tolgee/react. This is the DRY rule: one hook, one source of
 * truth. If Tolgee's API changes, only this file needs updating.
 */
import { useTranslate } from "@tolgee/react";

export function useT() {
  return useTranslate();
}
