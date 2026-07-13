"use client";

import { UploadView } from "@/components/upload";
import { RequireAuth } from "@/components/shell";

export default function UploadHistoryPage() {
  return (
    <RequireAuth>
      <UploadView />
    </RequireAuth>
  );
}
