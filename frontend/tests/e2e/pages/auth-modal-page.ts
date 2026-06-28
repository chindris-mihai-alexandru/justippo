import { Page, Locator } from "@playwright/test";

export class AuthModalPage {
  readonly page: Page;
  readonly modal: Locator;
  readonly title: Locator;
  readonly homeserverInput: Locator;
  readonly usernameInput: Locator;
  readonly gdprCheckbox: Locator;
  readonly connectBtn: Locator;
  readonly cancelBtn: Locator;
  
  // Navigation elements
  readonly navLoginBtn: Locator;
  readonly navLogoutBtn: Locator;

  constructor(page: Page) {
    this.page = page;
    this.modal = page.locator('dialog[aria-labelledby="matrix-modal-title"]');
    this.title = page.locator("#matrix-modal-title");
    this.homeserverInput = page.locator("#matrix-homeserver");
    this.usernameInput = page.locator("#matrix-username");
    this.gdprCheckbox = page.locator("#matrix-gdpr-consent");
    this.connectBtn = page.locator("#btn-matrix-connect");
    this.cancelBtn = page.locator("#btn-matrix-cancel");
    
    this.navLoginBtn = page.locator("#nav-btn-login");
    this.navLogoutBtn = page.locator("#nav-btn-logout");
  }

  async fillForm(username: string, homeserver: string = "matrix.example.com") {
    await this.homeserverInput.fill(homeserver);
    await this.usernameInput.fill(username);
  }

  async checkGdpr() {
    await this.gdprCheckbox.check();
  }

  async connect() {
    await this.connectBtn.click();
  }

  async cancel() {
    await this.cancelBtn.click();
  }

  async openFromNav() {
    await this.navLoginBtn.click();
  }

  async logoutFromNav() {
    await this.navLogoutBtn.click();
  }
}
