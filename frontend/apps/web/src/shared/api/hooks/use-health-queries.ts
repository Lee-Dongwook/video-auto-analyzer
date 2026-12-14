import { useQuery } from "@tanstack/react-query";
import { healthApi } from "../health-api";

export const healthQueryKeys = {
  all: ["health"] as const,
  liveness: () => [...healthQueryKeys.all, "liveness"] as const,
  readiness: () => [...healthQueryKeys.all, "readiness"] as const,
};

export function useLivenessQuery() {
  return useQuery({
    queryKey: healthQueryKeys.liveness(),
    queryFn: healthApi.checkLiveness,
    refetchInterval: 10_000,
    retry: 1,
  });
}

export function useReadinessQuery() {
  return useQuery({
    queryKey: healthQueryKeys.readiness(),
    queryFn: healthApi.checkReadiness,
    refetchInterval: 10_000,
    retry: 1,
  });
}
