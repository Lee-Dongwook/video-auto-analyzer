import { useQuery } from "@tanstack/react-query";

import { timelineApi } from "../api/timeline-api";

export const timelineKeys = {
  all: ["timelines"] as const,
  detail: (timelineId: string) => [...timelineKeys.all, timelineId] as const,
};

export function useTimeline(timelineId: string | null) {
  return useQuery({
    queryKey: timelineKeys.detail(timelineId ?? ""),
    queryFn: () => timelineApi.get(timelineId!),
    enabled: Boolean(timelineId),
  });
}
