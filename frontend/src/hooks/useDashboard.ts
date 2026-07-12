"use client";

import { useMemo } from "react";
import { useDemo } from "@/context/DemoContext";
import { MOCK_ACTIVITY } from "@/data/mockData";
import type { ActivityItem } from "@/data/mockData";

export type DashboardViewState = "loading" | "success" | "error" | "empty";

interface UseDashboardOptions {
  readonly forcedState?: DashboardViewState;
}

interface DashboardStatusCard {
  readonly label: string;
  readonly badgeText: string;
  readonly badgeVariant: "success" | "warning" | "info";
}

interface UseDashboardResult {
  readonly viewState: DashboardViewState;
  readonly showSampleBanner: boolean;
  readonly statusCards: readonly DashboardStatusCard[];
  readonly activity: readonly ActivityItem[];
  readonly errorMessage: string | null;
  readonly retry: () => void;
}

export function useDashboard({
  forcedState,
}: Readonly<UseDashboardOptions> = {}): UseDashboardResult {
  const { status, isDemoMode, retry } = useDemo();

  return useMemo(() => {
    if (forcedState) {
      const forcedCards: readonly DashboardStatusCard[] =
        forcedState === "success" || forcedState === "empty"
          ? [
              { label: "API", badgeText: "Online", badgeVariant: "success" },
              { label: "Languages", badgeText: "EN · DE · FR", badgeVariant: "info" },
            ]
          : [];

      return {
        viewState: forcedState,
        showSampleBanner: forcedState === "success" && isDemoMode,
        statusCards: forcedCards,
        activity: forcedState === "empty" ? [] : MOCK_ACTIVITY,
        errorMessage:
          forcedState === "error"
            ? "Unable to load dashboard data. Please try again."
            : null,
        retry,
      };
    }

    if (status === "connecting") {
      return {
        viewState: "loading" as const,
        showSampleBanner: false,
        statusCards: [],
        activity: [],
        errorMessage: null,
        retry,
      };
    }

    if (status === "error") {
      return {
        viewState: "error" as const,
        showSampleBanner: false,
        statusCards: [],
        activity: [],
        errorMessage: "Unable to load dashboard data. Please try again.",
        retry,
      };
    }

    const activity = MOCK_ACTIVITY;
    const isEmpty = activity.length === 0;

    return {
      viewState: isEmpty ? ("empty" as const) : ("success" as const),
      showSampleBanner: isDemoMode,
      statusCards: [
        {
          label: "API",
          badgeText: status === "healthy" ? "Online" : "Sample data",
          badgeVariant: status === "healthy" ? "success" : "warning",
        },
        { label: "Languages", badgeText: "EN · DE · FR", badgeVariant: "info" },
      ],
      activity,
      errorMessage: null,
      retry,
    };
  }, [forcedState, status, isDemoMode, retry]);
}
