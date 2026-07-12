"use client";

import * as Sentry from "@sentry/nextjs";
import { useEffect } from "react";
import { ErrorView } from "@/components/system";

interface ErrorPageProps {
  readonly error: Error & { digest?: string };
  readonly reset: () => void;
}

export default function ErrorPage({ error, reset }: Readonly<ErrorPageProps>) {
  useEffect(() => {
    if (process.env.NEXT_PUBLIC_SENTRY_DSN) {
      Sentry.captureException(error);
    }
  }, [error]);

  return <ErrorView onRetry={reset} />;
}
