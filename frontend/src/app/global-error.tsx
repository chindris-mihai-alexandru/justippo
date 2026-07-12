"use client";
// SPDX-License-Identifier: MIT

import * as Sentry from "@sentry/nextjs";
import { useEffect } from "react";
import { ErrorView } from "@/components/system";

export default function GlobalError({ error }: { error: Error & { digest?: string } }) {
  useEffect(() => {
    if (process.env.NEXT_PUBLIC_SENTRY_DSN) {
      Sentry.captureException(error);
    }
  }, [error]);

  return (
    <html lang="en">
      <body className="min-h-screen bg-surface font-sans antialiased">
        <ErrorView />
      </body>
    </html>
  );
}
