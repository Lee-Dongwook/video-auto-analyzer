import type {
  AudioAnalysisResponse,
  SceneDetectionResponse,
  VideoIntelligenceResponse,
  VideoMetadata,
  VideoUploadResponse,
  VideoVisualAnalysisResponse,
} from "@/entities/video/api/types";

import {
  mockAudioAnalysis,
  mockIntelligence,
  mockScenes,
  mockVideoMetadata,
  mockVideoUpload,
  mockVisualAnalysis,
} from "../data/video";
import { clone, delay } from "../utils";

let currentUpload = clone(mockVideoUpload);

export const mockVideoApi = {
  async upload(file: File): Promise<VideoUploadResponse> {
    await delay(500);

    currentUpload = {
      ...mockVideoUpload,
      filename: file.name,
      content_type: file.type || "video/mp4",
      size: file.size,
    };

    return clone(currentUpload);
  },

  async getMetadata(_videoId: string): Promise<VideoMetadata> {
    await delay();
    return clone(mockVideoMetadata);
  },

  async detectScenes(_videoId: string): Promise<SceneDetectionResponse> {
    await delay(700);

    return {
      video_id: currentUpload.video_id,
      scene_count: mockScenes.length,
      scenes: clone(mockScenes),
    };
  },

  async analyzeVisuals(_videoId: string): Promise<VideoVisualAnalysisResponse> {
    await delay(1000);

    return {
      video_id: currentUpload.video_id,
      scene_count: mockVisualAnalysis.length,
      scenes: clone(mockVisualAnalysis),
    };
  },

  async analyzeAudio(_videoId: string): Promise<AudioAnalysisResponse> {
    await delay(1000);
    return clone(mockAudioAnalysis);
  },

  async analyzeIntelligence(
    _videoId: string,
  ): Promise<VideoIntelligenceResponse> {
    await delay(1200);
    return clone(mockIntelligence);
  },
};
