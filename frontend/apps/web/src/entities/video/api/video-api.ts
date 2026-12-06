import { apiClient } from "@/shared/api/client";

import type {
  AudioAnalysisResponse,
  SceneDetectionResponse,
  VideoIntelligenceResponse,
  VideoMetadata,
  VideoUploadResponse,
  VideoVisualAnalysisResponse,
} from "./types";

export const videoApi = {
  upload(file: File): Promise<VideoUploadResponse> {
    const formData = new FormData();
    formData.append("file", file);

    return apiClient<VideoUploadResponse>("/videos", {
      method: "POST",
      body: formData,
    });
  },

  getMetadata(videoId: string): Promise<VideoMetadata> {
    return apiClient(`/videos/${videoId}/metadata`);
  },

  detectScenes(videoId: string): Promise<SceneDetectionResponse> {
    return apiClient(`/videos/${videoId}/scenes`, {
      method: "POST",
    });
  },

  analyzeVisuals(videoId: string): Promise<VideoVisualAnalysisResponse> {
    return apiClient(`/videos/${videoId}/visual-analysis`, {
      method: "POST",
    });
  },

  analyzeAudio(videoId: string): Promise<AudioAnalysisResponse> {
    return apiClient(`/videos/${videoId}/audio-analysis`, {
      method: "POST",
    });
  },

  analyzeIntelligence(videoId: string): Promise<VideoIntelligenceResponse> {
    return apiClient(`/videos/${videoId}/intelligence`, {
      method: "POST",
    });
  },
};
