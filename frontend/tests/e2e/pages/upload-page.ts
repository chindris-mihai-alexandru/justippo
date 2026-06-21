import type { Page, Locator } from "@playwright/test";

/**
 * Page Object: Upload page (/upload)
 */
export class UploadPage {
  readonly page: Page;
  readonly dropZone: Locator;
  readonly fileInput: Locator;
  readonly targetLangSelect: Locator;
  readonly submitBtn: Locator;
  readonly cancelBtn: Locator;
  readonly errorRegion: Locator;
  readonly statusDone: Locator;
  readonly statusError: Locator;
  readonly statusUploading: Locator;
  readonly statusTranslating: Locator;

  constructor(page: Page) {
    this.page = page;
    this.dropZone = page.locator("#drop-zone");
    this.fileInput = page.locator("#file-input");
    this.targetLangSelect = page.locator('[data-testid="upload-target-lang"]');
    this.submitBtn = page.locator('[data-testid="btn-upload-submit"]');
    this.cancelBtn = page.locator('[data-testid="btn-upload-cancel"]');
    this.errorRegion = page.locator("#upload-error-region");
    this.statusDone = page.locator('[data-testid="upload-status-done"]');
    this.statusError = page.locator('[data-testid="upload-status-error"]');
    this.statusUploading = page.locator('[data-testid="upload-status-uploading"]');
    this.statusTranslating = page.locator('[data-testid="upload-status-translating"]');
  }

  async goto(): Promise<void> {
    await this.page.goto("/upload");
  }
}
