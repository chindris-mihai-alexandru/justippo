"use client";

import { RequireAuth } from "@/components/shell";
import { CompareView } from "@/components/compare";

export default function ComparePage() {
  return (
    <RequireAuth>
      <CompareView />
    </RequireAuth>
  );
}
