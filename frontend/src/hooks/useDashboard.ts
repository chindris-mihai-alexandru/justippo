"use client";

import { useMemo } from "react";
import { useOfflineMode } from "@/context/OfflineModeContext";
import { DASHBOARD_ERROR_COPY, DASHBOARD_STATUS_BADGES, MOCK_ACTIVITY } from "@/data/mockData";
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

interface DashboardStat {
  readonly label: string;
  readonly value: string;
}

interface DashboardDocument {
  readonly id: string;
  readonly name: string;
  readonly languagePair: string;
  readonly date: string;
}

interface DashboardSearch {
  readonly id: string;
  readonly query: string;
  readonly time: string;
}

interface UseDashboardResult {
  readonly viewState: DashboardViewState;
  readonly statusCards: readonly DashboardStatusCard[];
  readonly activity: readonly ActivityItem[];
  readonly stats: readonly DashboardStat[];
  readonly documents: readonly DashboardDocument[];
  readonly searches: readonly DashboardSearch[];
  readonly errorMessage: string | null;
  readonly retry: () => void;
}

export function useDashboard({
  forcedState,
}: Readonly<UseDashboardOptions> = {}): UseDashboardResult {
  const { status, retry } = useOfflineMode();

  return useMemo(() => {
    if (forcedState) {
      const forcedCards: readonly DashboardStatusCard[] =
        forcedState === "success" || forcedState === "empty"
          ? [
              { label: "API", badgeText: DASHBOARD_STATUS_BADGES.online, badgeVariant: "success" },
              {
                label: "Languages",
                badgeText: DASHBOARD_STATUS_BADGES.languages,
                badgeVariant: "info",
              },
            ]
          : [];

      return {
        viewState: forcedState,
        statusCards: forcedCards,
        activity: forcedState === "empty" ? [] : MOCK_ACTIVITY,
        stats: [],
        documents: [],
        searches: [],
        errorMessage: forcedState === "error" ? DASHBOARD_ERROR_COPY.unavailable : null,
        retry,
      };
    }

    if (status === "connecting") {
      return {
        viewState: "loading" as const,
        statusCards: [],
        activity: [],
        stats: [],
        documents: [],
        searches: [],
        errorMessage: null,
        retry,
      };
    }

    if (status === "error") {
      return {
        viewState: "error" as const,
        statusCards: [],
        activity: [],
        stats: [],
        documents: [],
        searches: [],
        errorMessage: DASHBOARD_ERROR_COPY.unavailable,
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
          badgeText:
            status === "healthy" ? DASHBOARD_STATUS_BADGES.online : DASHBOARD_STATUS_BADGES.sample,
          badgeVariant: status === "healthy" ? "success" : "warning",
        },
        {
          label: "Languages",
          badgeText: DASHBOARD_STATUS_BADGES.languages,
          badgeVariant: "info",
        },
      ],
      activity,
      stats: [
        { label: "Documents uploaded", value: "12" },
        { label: "Translations", value: "34" },
        { label: "Searches", value: "56" },
      ],
      documents: [
        { id: "1", name: "Sample Document", languagePair: "EN → DE", date: "2026-07-12" },
      ],
      searches: [{ id: "1", query: "GDPR compliance", time: "2 min ago" }],
      errorMessage: null,
      retry,
    };
  }, [forcedState, status, retry]);
}
