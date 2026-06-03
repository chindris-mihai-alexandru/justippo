/**
 * EvidenceEU — Cloudflare Worker Entry Point
 *
 * Responsibilities:
 * - Proxy all /api/v1/* requests to the FastAPI backend origin
 * - Pass through original request headers including CF-Ray
 * - Read the FastAPI origin URL from the FASTAPI_ORIGIN environment variable
 * - Return all other requests unmodified (or a 404 for unknown routes)
 */

export interface Env {
  /** Base URL of the FastAPI backend, e.g. https://backend.example.com */
  FASTAPI_ORIGIN: string;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    // Only proxy /api/v1/* — let everything else fall through to a 404
    if (!url.pathname.startsWith("/api/v1/")) {
      return new Response("Not Found", { status: 404 });
    }

    const origin = env.FASTAPI_ORIGIN.replace(/\/$/, "");
    const targetUrl = `${origin}${url.pathname}${url.search}`;

    // Clone and forward all original headers, adding CF-Ray if present
    const forwardedHeaders = new Headers(request.headers);
    const cfRay = request.headers.get("CF-Ray");
    if (cfRay) {
      forwardedHeaders.set("CF-Ray", cfRay);
    }

    const proxyRequest = new Request(targetUrl, {
      method: request.method,
      headers: forwardedHeaders,
      body: request.body,
      // Required for streaming response bodies (SSE)
      duplex: "half",
    } as RequestInit & { duplex: string });

    return fetch(proxyRequest);
  },
} satisfies ExportedHandler<Env>;
