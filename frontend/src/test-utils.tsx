import { useMemo, type ReactElement, type ReactNode } from "react";
import { render, type RenderOptions } from "@testing-library/react";
import { TolgeeProvider } from "@tolgee/react";
import { createTolgeeInstance } from "@/lib/tolgee";

interface TestI18nProviderProps {
  readonly children: ReactNode;
}

export function TestI18nProvider({ children }: Readonly<TestI18nProviderProps>) {
  const tolgee = useMemo(() => createTolgeeInstance(), []);

  return (
    <TolgeeProvider tolgee={tolgee} fallback="Loading translations…">
      {children}
    </TolgeeProvider>
  );
}

export function renderWithI18n(ui: ReactElement, options?: Omit<RenderOptions, "wrapper">) {
  return render(ui, { wrapper: TestI18nProvider, ...options });
}
