/**
 * File factories for E2E upload tests.
 *
 * All factories use setInputFiles on the hidden #file-input element.
 * Playwright's setInputFiles works on hidden inputs via CDP, bypassing
 * CSS visibility — this is intentional and cross-browser safe.
 */

import type { Page } from "@playwright/test";

/** Set an oversized PDF (16 MB) — triggers client-side size rejection */
export async function setOversizedFile(page: Page): Promise<void> {
  await page.locator("#file-input").setInputFiles({
    name: "oversized.pdf",
    mimeType: "application/pdf",
    buffer: Buffer.alloc(16 * 1024 * 1024),
  });
}

/** Set an unsupported file type — triggers client-side type rejection */
export async function setUnsupportedFile(page: Page): Promise<void> {
  await page.locator("#file-input").setInputFiles({
    name: "document.txt",
    mimeType: "text/plain",
    buffer: Buffer.from("plain text content"),
  });
}

/** Set a valid small PDF — passes client-side validation */
export async function setValidFile(
  page: Page,
  filename = "test.pdf"
): Promise<void> {
  await page.locator("#file-input").setInputFiles({
    name: filename,
    mimeType: "application/pdf",
    buffer: Buffer.from("%PDF-1.4 minimal test fixture"),
  });
}
