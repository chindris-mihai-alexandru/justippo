import { CompareView } from "@/components/compare";
import { RequireAuth } from "@/components/shell";
import { COMPARE_ROUTE_IDS } from "@/data/routeParams";

export function generateStaticParams() {
  return COMPARE_ROUTE_IDS.map((id) => ({ id }));
}

export default function CompareDocumentPage() {
  return (
    <RequireAuth>
      <CompareView />
    </RequireAuth>
  );
}
