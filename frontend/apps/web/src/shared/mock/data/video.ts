import type {
  AudioAnalysisResponse,
  Scene,
  SceneAnalysis,
  VideoIntelligenceResponse,
  VideoMetadata,
  VideoUploadResponse,
} from "@/entities/video/api/types";

import { MOCK_VIDEO_ID } from "../utils";

export const mockVideoUpload: VideoUploadResponse = {
  video_id: MOCK_VIDEO_ID,
  filename: "travel-vlog-demo.mp4",
  content_type: "video/mp4",
  size: 48_500_000,
  status: "uploaded",
};

export const mockVideoMetadata: VideoMetadata = {
  video_id: MOCK_VIDEO_ID,
  duration_seconds: 155,
  width: 1920,
  height: 1080,
  fps: 30,
  frame_count: 4650,
  video_codec: "h264",
  has_audio: true,
};

export const mockScenes: Scene[] = Array.from({ length: 12 }, (_, index) => {
  const start = index * 12;

  return {
    scene_number: index + 1,
    start_seconds: start,
    end_seconds: Math.min(start + 12, 155),
    duration_seconds: Math.min(12, 155 - start),
    keyframe_filename: `scene-${String(index + 1).padStart(2, "0")}.jpg`,
  };
});

export const mockVisualAnalysis: SceneAnalysis[] = [
  {
    scene_number: 1,
    start_seconds: 0,
    end_seconds: 12,
    keyframe_filename: "scene-01.jpg",
    analysis: {
      description: "A cinematic aerial view of a mountain landscape.",
      objects: ["mountain", "forest", "sky"],
      actions: ["camera movement", "aerial shot"],
      mood: ["peaceful", "cinematic"],
      tags: ["travel", "nature", "drone"],
    },
  },
  {
    scene_number: 2,
    start_seconds: 12,
    end_seconds: 24,
    keyframe_filename: "scene-02.jpg",
    analysis: {
      description: "A person walking along a beautiful lakeside trail.",
      objects: ["person", "lake", "trees"],
      actions: ["walking"],
      mood: ["relaxing", "adventurous"],
      tags: ["hiking", "lake", "travel"],
    },
  },
  {
    scene_number: 3,
    start_seconds: 24,
    end_seconds: 36,
    keyframe_filename: "scene-03.jpg",
    analysis: {
      description: "A close-up shot of waves moving across the water.",
      objects: ["water", "waves", "rocks"],
      actions: ["waves moving"],
      mood: ["calm", "serene"],
      tags: ["ocean", "nature"],
    },
  },
];

export const mockAudioAnalysis: AudioAnalysisResponse = {
  video_id: MOCK_VIDEO_ID,
  language: "en",
  language_probability: 0.98,
  transcript:
    "This is where our journey begins. The mountains were incredible. Sometimes the best moments are the ones we never planned.",
  segments: [
    {
      start_seconds: 2,
      end_seconds: 7,
      text: "This is where our journey begins.",
    },
    {
      start_seconds: 18,
      end_seconds: 24,
      text: "The mountains were incredible.",
    },
    {
      start_seconds: 42,
      end_seconds: 51,
      text: "Sometimes the best moments are the ones we never planned.",
    },
  ],
};

export const mockIntelligence: VideoIntelligenceResponse = {
  video_id: MOCK_VIDEO_ID,
  summary:
    "A cinematic travel vlog capturing a peaceful journey through mountains, lakes, and natural landscapes.",
  main_topic: "Travel vlog",
  key_events: [
    "Opening aerial landscape",
    "Walking along a lakeside trail",
    "Exploring the surrounding nature",
    "Capturing sunset scenery",
  ],
  overall_mood: ["peaceful", "cinematic", "inspiring"],
  target_audience: ["travel lovers", "young adults", "lifestyle viewers"],
  content_potential: [
    "Short-form travel highlights",
    "Cinematic nature montage",
    "Inspirational travel story",
  ],
  suggested_formats: ["YouTube Shorts", "Instagram Reels", "TikTok"],
};
