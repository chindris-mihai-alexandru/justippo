import { Page, Locator } from "@playwright/test";

export class AuthModalPage {
  readonly page: Page;
  readonly overlay: Locator;
  readonly modal: Locator;
  readonly title: Locator;
  readonly emailInput: Locator;
  readonly passwordInput: Locator;
  readonly submitBtn: Locator;
  readonly errorBanner: Locator;
  readonly loadingState: Locator;

  // Navigation elements
  readonly navLoginBtn: Locator;
  readonly navLogoutBtn: Locator;

  constructor(page: Page) {
    this.page = page;
    this.overlay = page.locator('[data-testid="matrix-login-overlay"]');
    this.modal = this.overlay.locator('[data-testid="matrix-login-form"]').locator(".."); // parent div
    this.title = page.locator("h2:has-text('Sign in to EvidenceEU')");
    this.emailInput = page.locator('[data-testid="matrix-login-email"]');
    this.passwordInput = page.locator('[data-testid="matrix-login-password"]');
    this.submitBtn = page.locator('[data-testid="matrix-login-submit"]');
    this.errorBanner = page.locator('[data-testid="matrix-login-error"]');
    this.loadingState = page.locator('[data-testid="matrix-login-loading"]');

    this.navLoginBtn = page.locator('button:has-text("Sign in")');
    this.navLogoutBtn = page.locator('button:has-text("Sign out")');
  }

  async fillForm(email: string, password: string = "password123") {
    await this.emailInput.fill(email);
    await this.passwordInput.fill(password);
  }

  async submit() {
    await this.submitBtn.click();
  }

  async openFromNav() {
    await this.navLoginBtn.click();
    await this.overlay.waitFor({ state: "visible", timeout: 5_000 });
  }

  async logoutFromNav() {
    await this.navLogoutBtn.click();
  }
}
