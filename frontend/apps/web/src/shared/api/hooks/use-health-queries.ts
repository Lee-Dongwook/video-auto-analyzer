import { useQuery } from "@tanstack/react-query";

import { healthApi } from "../health-api";

export const healthKeys = {
  all: ["health"] as const,
  live: () => [...healthKeys.all, "live"] as const,
  ready: () => [...healthKeys.all, "ready"] as const,
};

export function useHealthCheck() {
  return useQuery({
    queryKey: healthKeys.live(),
    queryFn: healthApi.checkLive,
    refetchInterval: 30_000,
  });
}

export function useReadinessCheck() {
  return useQuery({
    queryKey: healthKeys.ready(),
    queryFn: healthApi.checkReady,
    refetchInterval: 30_000,
  });
}
