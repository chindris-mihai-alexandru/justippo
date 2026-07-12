export const ANONYMOUS_ROUTES = [
  "/",
  "/login",
  "/register",
  "/onboarding",
  "/search",
  "/chat",
  "/public",
] as const;

export function isAnonymousRoute(pathname: string): boolean {
  return (ANONYMOUS_ROUTES as readonly string[]).includes(pathname);
}
