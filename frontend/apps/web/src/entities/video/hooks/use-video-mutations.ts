import { useMutation } from "@tanstack/react-query";

import { videoApi } from "../api/video-api";

export function useUploadVideo() {
  return useMutation({
    mutationFn: (file: File) => videoApi.upload(file),
  });
}

export function useDetectScenes() {
  return useMutation({
    mutationFn: (videoId: string) => videoApi.detectScenes(videoId),
  });
}

export function useAnalyzeVisuals() {
  return useMutation({
    mutationFn: (videoId: string) => videoApi.analyzeVisuals(videoId),
  });
}

export function useAnalyzeAudio() {
  return useMutation({
    mutationFn: (videoId: string) => videoApi.analyzeAudio(videoId),
  });
}

export function useAnalyzeIntelligence() {
  return useMutation({
    mutationFn: (videoId: string) => videoApi.analyzeIntelligence(videoId),
  });
}
