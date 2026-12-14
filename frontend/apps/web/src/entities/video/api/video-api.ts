import { apiClient } from "@/shared/api/client";
import { env } from "@/shared/config/env";
import { mockVideoApi } from "@/shared/mock/services/mock-video-api";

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
    if (env.useMock) return mockVideoApi.upload(file);

    const formData = new FormData();
    formData.append("file", file);

    return apiClient<VideoUploadResponse>("/videos", {
      method: "POST",
      body: formData,
    });
  },

  getMetadata(videoId: string): Promise<VideoMetadata> {
    if (env.useMock) return mockVideoApi.getMetadata(videoId);

    return apiClient(`/videos/${videoId}/metadata`);
  },

  detectScenes(videoId: string): Promise<SceneDetectionResponse> {
    if (env.useMock) return mockVideoApi.detectScenes(videoId);

    return apiClient(`/videos/${videoId}/scenes`, {
      method: "POST",
    });
  },

  analyzeVisuals(videoId: string): Promise<VideoVisualAnalysisResponse> {
    if (env.useMock) return mockVideoApi.analyzeVisuals(videoId);

    return apiClient(`/videos/${videoId}/visual-analysis`, {
      method: "POST",
    });
  },

  analyzeAudio(videoId: string): Promise<AudioAnalysisResponse> {
    if (env.useMock) return mockVideoApi.analyzeAudio(videoId);

    return apiClient(`/videos/${videoId}/audio-analysis`, {
      method: "POST",
    });
  },

  analyzeIntelligence(videoId: string): Promise<VideoIntelligenceResponse> {
    if (env.useMock) return mockVideoApi.analyzeIntelligence(videoId);

    return apiClient(`/videos/${videoId}/intelligence`, {
      method: "POST",
    });
  },
};
