interface PrimaryNavigationItem {
  readonly href: string;
  readonly label: string;
}

const PUBLIC_NAVIGATION_ITEMS: readonly PrimaryNavigationItem[] = [
  { href: "/search", label: "Search" },
  { href: "/chat", label: "Chat" },
  { href: "/translation", label: "Translate" },
];

const AUTHENTICATED_NAVIGATION_ITEMS: readonly PrimaryNavigationItem[] = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/exchange", label: "Exchange" },
];

/** Returns the canonical primary navigation in its product-defined order. */
export function usePrimaryNavigation(
  isAuthenticated: boolean
): readonly PrimaryNavigationItem[] {
  return isAuthenticated
    ? [...PUBLIC_NAVIGATION_ITEMS, ...AUTHENTICATED_NAVIGATION_ITEMS]
    : PUBLIC_NAVIGATION_ITEMS;
}
