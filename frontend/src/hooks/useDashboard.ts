"use client";

import { useMemo } from "react";
import { useDemo } from "@/context/DemoContext";
import {
  DASHBOARD_DOCUMENTS,
  DASHBOARD_STATS,
  MOCK_ACTIVITY,
  RECENT_SEARCHES,
} from "@/data/mockData";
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
  readonly statusCards: readonly DashboardStatusCard[];
  readonly activity: readonly ActivityItem[];
  readonly documents: readonly (typeof DASHBOARD_DOCUMENTS)[number][];
  readonly searches: readonly (typeof RECENT_SEARCHES)[number][];
  readonly stats: readonly (typeof DASHBOARD_STATS)[number][];
  readonly errorMessage: string | null;
  readonly retry: () => void;
}

export function useDashboard({
  forcedState,
}: Readonly<UseDashboardOptions> = {}): UseDashboardResult {
  const { status, retry } = useDemo();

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
        statusCards: forcedCards,
        activity: forcedState === "empty" ? [] : MOCK_ACTIVITY,
        documents: forcedState === "empty" ? [] : DASHBOARD_DOCUMENTS,
        searches: forcedState === "empty" ? [] : RECENT_SEARCHES,
        stats: forcedState === "empty" ? [] : DASHBOARD_STATS,
        errorMessage:
          forcedState === "error" ? "Unable to load dashboard data. Please try again." : null,
        retry,
      };
    }

    if (status === "connecting") {
      return {
        viewState: "loading" as const,
        statusCards: [],
        activity: [],
        documents: [],
        searches: [],
        stats: [],
        errorMessage: null,
        retry,
      };
    }

    if (status === "error") {
      return {
        viewState: "error" as const,
        statusCards: [],
        activity: [],
        documents: [],
        searches: [],
        stats: [],
        errorMessage: "Unable to load dashboard data. Please try again.",
        retry,
      };
    }

    const activity = MOCK_ACTIVITY;
    const isEmpty = activity.length === 0;

    return {
      viewState: isEmpty ? ("empty" as const) : ("success" as const),
      statusCards: [
        {
          label: "API",
          badgeText: "Online",
          badgeVariant: "success",
        },
        { label: "Languages", badgeText: "EN · DE · FR", badgeVariant: "info" },
      ],
      activity,
      documents: DASHBOARD_DOCUMENTS,
      searches: RECENT_SEARCHES,
      stats: DASHBOARD_STATS,
      errorMessage: null,
      retry,
    };
  }, [forcedState, status, retry]);
}
