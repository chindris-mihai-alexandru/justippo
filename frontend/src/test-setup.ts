// SPDX-License-Identifier: MIT
// Global test setup — imports jest-dom matchers (toBeInTheDocument, toHaveAttribute, etc.)
import "@testing-library/jest-dom";
import { vi } from "vitest";

Object.defineProperty(window, "matchMedia", {
  writable: true,
  value: vi.fn().mockImplementation((query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
});

class MockIntersectionObserver implements IntersectionObserver {
  readonly root: Element | Document | null = null;
  readonly rootMargin = "";
  readonly thresholds: ReadonlyArray<number> = [];

  constructor(
    private readonly callback: IntersectionObserverCallback,
    _options?: IntersectionObserverInit
  ) {}

  observe(target: Element): void {
    this.callback([{ isIntersecting: true, target } as IntersectionObserverEntry], this);
  }

  unobserve(): void {}
  disconnect(): void {}
  takeRecords(): IntersectionObserverEntry[] {
    return [];
  }
}

Object.defineProperty(window, "IntersectionObserver", {
  writable: true,
  value: MockIntersectionObserver,
});

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: vi.fn(),
    replace: vi.fn(),
    prefetch: vi.fn(),
    back: vi.fn(),
    forward: vi.fn(),
    refresh: vi.fn(),
    pathname: "/",
    query: {},
    asPath: "/",
  }),
  useSearchParams: () => new URLSearchParams(),
  usePathname: () => "/",
}));

if (typeof window.localStorage === "undefined" || typeof window.localStorage.clear !== "function") {
  const store: Record<string, string> = {};
  window.localStorage = {
    getItem: (k: string) => store[k] ?? null,
    setItem: (k: string, v: string) => {
      store[k] = v;
    },
    removeItem: (k: string) => {
      delete store[k];
    },
    clear: () => {
      for (const k in store) delete store[k];
    },
    get length() {
      return Object.keys(store).length;
    },
    key: (i: number) => Object.keys(store)[i] ?? null,
  } as Storage;
}

if (
  typeof window.sessionStorage === "undefined" ||
  typeof window.sessionStorage.clear !== "function"
) {
  const sstore: Record<string, string> = {};
  window.sessionStorage = {
    getItem: (k: string) => sstore[k] ?? null,
    setItem: (k: string, v: string) => {
      sstore[k] = v;
    },
    removeItem: (k: string) => {
      delete sstore[k];
    },
    clear: () => {
      for (const k in sstore) delete sstore[k];
    },
    get length() {
      return Object.keys(sstore).length;
    },
    key: (i: number) => Object.keys(sstore)[i] ?? null,
  } as Storage;
}
