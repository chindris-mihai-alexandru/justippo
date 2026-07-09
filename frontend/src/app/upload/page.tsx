"use client";

import { RequireAuth } from "@/components/shell";
import { UploadView } from "@/components/upload";

export default function UploadPage() {
  return (
    <RequireAuth>
      <UploadView />
    </RequireAuth>
  );
}
