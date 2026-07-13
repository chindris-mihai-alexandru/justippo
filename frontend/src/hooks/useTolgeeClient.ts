"use client";

import { useMemo } from "react";
import { createTolgeeInstance } from "@/lib/tolgee";

export function useTolgeeClient(): ReturnType<typeof createTolgeeInstance> {
  return useMemo(() => createTolgeeInstance(), []);
}
