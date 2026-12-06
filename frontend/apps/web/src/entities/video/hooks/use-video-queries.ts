import { useQuery } from "@tanstack/react-query";

import { videoApi } from "../api/video-api";

export const videoKeys = {
  all: ["videos"] as const,
  metadata: (videoId: string) =>
    [...videoKeys.all, videoId, "metadata"] as const,
};

export function useVideoMetadata(videoId: string | null) {
  return useQuery({
    queryKey: videoKeys.metadata(videoId ?? ""),
    queryFn: () => videoApi.getMetadata(videoId!),
    enabled: Boolean(videoId),
  });
}
