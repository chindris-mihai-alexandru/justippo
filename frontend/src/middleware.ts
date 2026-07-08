// SPDX-License-Identifier: MIT
/**
 * Locale detection middleware — Edge Runtime compatible.
 *
 * Reads NEXT_LOCALE cookie → Accept-Language header → defaults to "en".
 * Sets x-locale response header for downstream use.
 *
 * No Node.js APIs (fs, path, crypto) — Cloudflare Pages safe.
 */
import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

const SUPPORTED = ["en", "de", "fr"] as const;
const DEFAULT_LOCALE = "en";

function detectLocale(req: NextRequest): string {
  const cookieLocale = req.cookies.get("NEXT_LOCALE")?.value;
  if (cookieLocale && (SUPPORTED as readonly string[]).includes(cookieLocale)) {
    return cookieLocale;
  }
  const acceptLang = req.headers.get("accept-language") ?? "";
  for (const part of acceptLang.split(",")) {
    const tag = part.split(";")[0].trim().split("-")[0].toLowerCase();
    if ((SUPPORTED as readonly string[]).includes(tag)) return tag;
  }
  return DEFAULT_LOCALE;
}

export function middleware(req: NextRequest) {
  const locale = detectLocale(req);
  const res = NextResponse.next();
  res.headers.set("x-locale", locale);
  return res;
}

export const config = {
  matcher: ["/((?!_next|favicon.ico|apple-touch-icon.png|favicon.png).*)"],
};
