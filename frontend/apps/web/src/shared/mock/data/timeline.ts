import type { Timeline } from "@/entities/timeline/api/types";

import { MOCK_PROJECT_ID, MOCK_TIMELINE_ID, MOCK_VIDEO_ID } from "../utils";

export const mockTimeline: Timeline = {
  id: MOCK_TIMELINE_ID,
  project_id: MOCK_PROJECT_ID,
  name: "Travel Highlights - 30s",
  tracks: [
    {
      id: "00000000-0000-4000-8000-000000000010",
      name: "Video Track 1",
      type: "video",
      clips: [
        {
          id: "00000000-0000-4000-8000-000000000020",
          source_video_id: MOCK_VIDEO_ID,
          source_start: 12,
          source_end: 20,
          timeline_start: 0,
          type: "video",
        },
        {
          id: "00000000-0000-4000-8000-000000000021",
          source_video_id: MOCK_VIDEO_ID,
          source_start: 42,
          source_end: 52,
          timeline_start: 8,
          type: "video",
        },
        {
          id: "00000000-0000-4000-8000-000000000022",
          source_video_id: MOCK_VIDEO_ID,
          source_start: 75,
          source_end: 87,
          timeline_start: 18,
          type: "video",
        },
      ],
    },
    {
      id: "00000000-0000-4000-8000-000000000011",
      name: "Audio Track 1",
      type: "audio",
      clips: [
        {
          id: "00000000-0000-4000-8000-000000000023",
          source_video_id: MOCK_VIDEO_ID,
          source_start: 0,
          source_end: 30,
          timeline_start: 0,
          type: "audio",
        },
      ],
    },
  ],
};
