"use client";

import { useEffect } from "react";
import { getLaminarConfig, isLaminarEnabled } from "@/lib/laminar-config";

interface OtlpAttribute {
  readonly key: string;
  readonly value: { readonly stringValue: string };
}

interface OtlpSpan {
  readonly traceId: string;
  readonly spanId: string;
  readonly name: string;
  readonly kind: number;
  readonly startNs: string;
  readonly endNs: string;
  readonly attributes: readonly OtlpAttribute[];
  readonly status: { readonly code: number };
}

function generateId(byteLength: number): string {
  const bytes = new Uint8Array(byteLength);
  crypto.getRandomValues(bytes);
  return Array.from(bytes)
    .map((byte) => byte.toString(16).padStart(2, "0"))
    .join("");
}

function buildOtlpPayload(span: Readonly<OtlpSpan>) {
  return {
    resourceSpans: [
      {
        resource: {
          attributes: span.attributes.filter((attribute) => attribute.key === "service.name"),
        },
        scopeSpans: [
          {
            scope: { name: "evidence-eu.laminar-frontend" },
            spans: [
              {
                traceId: span.traceId,
                spanId: span.spanId,
                name: span.name,
                kind: span.kind,
                startTimeUnixNano: span.startNs,
                endTimeUnixNano: span.endNs,
                attributes: span.attributes.filter((attribute) => attribute.key !== "service.name"),
                status: span.status,
              },
            ],
          },
        ],
      },
    ],
  };
}

async function shipTraces(endpoint: string, apiKey: string, payload: unknown): Promise<void> {
  await fetch(endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${apiKey}`,
    },
    body: JSON.stringify(payload),
    keepalive: true,
  });
}

export function useLaminarInit(): void {
  useEffect(() => {
    if (!isLaminarEnabled()) return;

    const config = getLaminarConfig();
    if (!config.projectApiKey) return;

    const startNs = Date.now() * 1_000_000;
    const payload = buildOtlpPayload({
      traceId: generateId(16),
      spanId: generateId(8),
      name: window.location.pathname,
      kind: 2,
      startNs: startNs.toString(),
      endNs: (Date.now() * 1_000_000).toString(),
      attributes: [
        { key: "http.method", value: { stringValue: "GET" } },
        { key: "http.url", value: { stringValue: window.location.href } },
        { key: "lmnr.span.type", value: { stringValue: "DEFAULT" } },
        { key: "service.name", value: { stringValue: "evidence-eu-frontend" } },
      ],
      status: { code: 1 },
    });

    void shipTraces(config.endpoint, config.projectApiKey, payload).catch(() => undefined);
  }, []);
}
