import { useState } from "react";

import { useVideoMetadata } from "@/entities/video/hooks/use-video-queries";

import {
  useDetectScenes,
  useAnalyzeVisuals,
  useAnalyzeAudio,
  useAnalyzeIntelligence,
} from "@/entities/video/hooks/use-video-mutations";

import type {
  SceneDetectionResponse,
  VideoVisualAnalysisResponse,
  AudioAnalysisResponse,
  VideoIntelligenceResponse,
} from "@/entities/video/api/types";

interface VideoAnalysisProps {
  videoId: string;
}

function formatTime(seconds: number) {
  return `${Math.floor(seconds / 60)
    .toString()
    .padStart(2, "0")}:${Math.floor(seconds % 60)
    .toString()
    .padStart(2, "0")}`;
}

function VideoAnalysis({ videoId }: VideoAnalysisProps) {
  const metadataQuery = useVideoMetadata(videoId);

  const detectScenesMutation = useDetectScenes();
  const analyzeVisualsMutation = useAnalyzeVisuals();
  const analyzeAudioMutation = useAnalyzeAudio();
  const analyzeIntelligenceMutation = useAnalyzeIntelligence();

  const [sceneResult, setSceneResult] = useState<SceneDetectionResponse | null>(
    null,
  );

  const [visualResult, setVisualResult] =
    useState<VideoVisualAnalysisResponse | null>(null);

  const [audioResult, setAudioResult] = useState<AudioAnalysisResponse | null>(
    null,
  );

  const [intelligenceResult, setIntelligenceResult] =
    useState<VideoIntelligenceResponse | null>(null);

  async function handleDetectScenes() {
    try {
      const result = await detectScenesMutation.mutateAsync(videoId);
      setSceneResult(result);
      setVisualResult(null);
      setAudioResult(null);
      setIntelligenceResult(null);
    } catch {
      // Mutation error is displayed below.
    }
  }

  async function handleAnalyzeVisuals() {
    try {
      const result = await analyzeVisualsMutation.mutateAsync(videoId);
      setVisualResult(result);
      setIntelligenceResult(null);
    } catch {
      // Mutation error is displayed below.
    }
  }

  async function handleAnalyzeAudio() {
    try {
      const result = await analyzeAudioMutation.mutateAsync(videoId);
      setAudioResult(result);
      setIntelligenceResult(null);
    } catch {
      // Mutation error is displayed below.
    }
  }

  async function handleAnalyzeIntelligence() {
    try {
      const result = await analyzeIntelligenceMutation.mutateAsync(videoId);

      setIntelligenceResult(result);
    } catch {
      // Mutation error is displayed below.
    }
  }

  const isAnalyzing =
    detectScenesMutation.isPending ||
    analyzeVisualsMutation.isPending ||
    analyzeAudioMutation.isPending ||
    analyzeIntelligenceMutation.isPending;

  return (
    <div className="space-y-6">
      {/* Metadata */}
      <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
        <div className="mb-5">
          <h3 className="text-lg font-semibold">Video Metadata</h3>
          <p className="mt-1 text-sm text-zinc-400">
            Technical information extracted from the source video.
          </p>
        </div>

        {metadataQuery.isPending && (
          <p className="text-sm text-zinc-500">Loading metadata...</p>
        )}

        {metadataQuery.isError && (
          <p className="text-sm text-red-400">{metadataQuery.error.message}</p>
        )}

        {metadataQuery.data && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              {
                label: "Duration",
                value: `${metadataQuery.data.duration_seconds.toFixed(1)}s`,
              },
              {
                label: "Resolution",
                value: `${metadataQuery.data.width} × ${metadataQuery.data.height}`,
              },
              {
                label: "FPS",
                value: metadataQuery.data.fps.toFixed(2),
              },
              {
                label: "Frame Count",
                value: metadataQuery.data.frame_count.toLocaleString(),
              },
              {
                label: "Video Codec",
                value: metadataQuery.data.video_codec,
              },
              {
                label: "Audio",
                value: metadataQuery.data.has_audio ? "Available" : "None",
              },
            ].map((item) => (
              <div key={item.label} className="rounded-lg bg-zinc-950 p-4">
                <p className="text-xs text-zinc-500">{item.label}</p>
                <p className="mt-2 text-sm font-medium text-zinc-200">
                  {item.value}
                </p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Analysis Actions */}
      <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
        <div className="mb-5">
          <h3 className="text-lg font-semibold">Video Analysis Pipeline</h3>
          <p className="mt-1 text-sm text-zinc-400">
            Extract scenes, visual information, audio transcripts, and video
            intelligence.
          </p>
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <button
            type="button"
            onClick={handleDetectScenes}
            disabled={isAnalyzing}
            className="rounded-lg border border-zinc-700 px-4 py-3 text-left transition-colors hover:bg-zinc-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <p className="text-sm font-semibold">
              {detectScenesMutation.isPending
                ? "Detecting Scenes..."
                : "1. Scene Detection"}
            </p>
            <p className="mt-1 text-xs text-zinc-500">
              Detect scene boundaries and extract keyframes.
            </p>
          </button>

          <button
            type="button"
            onClick={handleAnalyzeVisuals}
            disabled={!sceneResult || isAnalyzing}
            className="rounded-lg border border-zinc-700 px-4 py-3 text-left transition-colors hover:bg-zinc-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <p className="text-sm font-semibold">
              {analyzeVisualsMutation.isPending
                ? "Analyzing Visuals..."
                : "2. Visual Analysis"}
            </p>
            <p className="mt-1 text-xs text-zinc-500">
              Analyze objects, actions, mood, and scene descriptions.
            </p>
          </button>

          <button
            type="button"
            onClick={handleAnalyzeAudio}
            disabled={!sceneResult || isAnalyzing}
            className="rounded-lg border border-zinc-700 px-4 py-3 text-left transition-colors hover:bg-zinc-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <p className="text-sm font-semibold">
              {analyzeAudioMutation.isPending
                ? "Analyzing Audio..."
                : "2. Audio Analysis"}
            </p>
            <p className="mt-1 text-xs text-zinc-500">
              Extract speech, language, and transcript segments.
            </p>
          </button>

          <button
            type="button"
            onClick={handleAnalyzeIntelligence}
            disabled={!visualResult || !audioResult || isAnalyzing}
            className="rounded-lg border border-zinc-700 px-4 py-3 text-left transition-colors hover:bg-zinc-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <p className="text-sm font-semibold">
              {analyzeIntelligenceMutation.isPending
                ? "Analyzing Intelligence..."
                : "3. Intelligence Analysis"}
            </p>
            <p className="mt-1 text-xs text-zinc-500">
              Generate an overall understanding of the video.
            </p>
          </button>
        </div>

        {[
          detectScenesMutation,
          analyzeVisualsMutation,
          analyzeAudioMutation,
          analyzeIntelligenceMutation,
        ].map(
          (mutation, index) =>
            mutation.isError && (
              <p key={index} className="mt-3 text-sm text-red-400">
                {mutation.error instanceof Error
                  ? mutation.error.message
                  : "Analysis failed."}
              </p>
            ),
        )}
      </section>

      {/* Scene Results */}
      {sceneResult && (
        <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
          <h3 className="text-lg font-semibold">
            Detected Scenes ({sceneResult.scene_count})
          </h3>

          <div className="mt-4 space-y-3">
            {sceneResult.scenes.map((scene) => (
              <div
                key={scene.scene_number}
                className="rounded-lg bg-zinc-950 p-4"
              >
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium">
                    Scene {scene.scene_number}
                  </p>
                  <span className="text-xs text-zinc-500">
                    {scene.duration_seconds.toFixed(2)}s
                  </span>
                </div>

                <p className="mt-2 text-xs text-zinc-400">
                  {formatTime(scene.start_seconds)} -{" "}
                  {formatTime(scene.end_seconds)}
                </p>

                <p className="mt-2 break-all font-mono text-xs text-zinc-600">
                  {scene.keyframe_filename}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Visual Results */}
      {visualResult && (
        <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
          <h3 className="text-lg font-semibold">
            Visual Analysis ({visualResult.scene_count})
          </h3>

          <div className="mt-4 space-y-4">
            {visualResult.scenes.map((scene) => (
              <div
                key={scene.scene_number}
                className="rounded-lg bg-zinc-950 p-4"
              >
                <p className="text-sm font-semibold">
                  Scene {scene.scene_number}
                </p>

                <p className="mt-2 text-sm text-zinc-300">
                  {scene.analysis.description}
                </p>

                {[
                  { label: "Objects", values: scene.analysis.objects },
                  { label: "Actions", values: scene.analysis.actions },
                  { label: "Mood", values: scene.analysis.mood },
                  { label: "Tags", values: scene.analysis.tags },
                ].map((group) => (
                  <div key={group.label} className="mt-3">
                    <p className="text-xs text-zinc-500">{group.label}</p>
                    <p className="mt-1 text-sm text-zinc-300">
                      {group.values.length > 0
                        ? group.values.join(", ")
                        : "None"}
                    </p>
                  </div>
                ))}
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Audio Results */}
      {audioResult && (
        <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
          <h3 className="text-lg font-semibold">Audio Analysis</h3>

          <div className="mt-4 rounded-lg bg-zinc-950 p-4">
            <p className="text-xs text-zinc-500">Detected Language</p>
            <p className="mt-1 text-sm text-zinc-200">
              {audioResult.language ?? "Unknown"}
              {audioResult.language_probability !== null &&
                ` (${(audioResult.language_probability * 100).toFixed(1)}%)`}
            </p>

            <p className="mt-4 text-xs text-zinc-500">Full Transcript</p>
            <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-zinc-300">
              {audioResult.transcript || "No transcript available."}
            </p>
          </div>

          <div className="mt-4 space-y-2">
            {audioResult.segments.map((segment, index) => (
              <div
                key={`${segment.start_seconds}-${index}`}
                className="flex gap-4 rounded-lg bg-zinc-950 p-3"
              >
                <span className="shrink-0 font-mono text-xs text-zinc-500">
                  {formatTime(segment.start_seconds)}
                </span>
                <p className="text-sm text-zinc-300">{segment.text}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Intelligence Results */}
      {intelligenceResult && (
        <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
          <h3 className="text-lg font-semibold">Video Intelligence</h3>

          <div className="mt-4 rounded-lg bg-zinc-950 p-4">
            <p className="text-xs text-zinc-500">Summary</p>
            <p className="mt-2 text-sm leading-6 text-zinc-300">
              {intelligenceResult.summary}
            </p>

            <p className="mt-4 text-xs text-zinc-500">Main Topic</p>
            <p className="mt-1 text-sm text-zinc-200">
              {intelligenceResult.main_topic}
            </p>
          </div>

          {[
            { label: "Key Events", values: intelligenceResult.key_events },
            { label: "Overall Mood", values: intelligenceResult.overall_mood },
            {
              label: "Target Audience",
              values: intelligenceResult.target_audience,
            },
            {
              label: "Content Potential",
              values: intelligenceResult.content_potential,
            },
            {
              label: "Suggested Formats",
              values: intelligenceResult.suggested_formats,
            },
          ].map((group) => (
            <div key={group.label} className="mt-4">
              <h4 className="text-sm font-semibold text-zinc-300">
                {group.label}
              </h4>
              <ul className="mt-2 list-inside list-disc space-y-1 text-sm text-zinc-400">
                {group.values.map((value, index) => (
                  <li key={`${value}-${index}`}>{value}</li>
                ))}
              </ul>
            </div>
          ))}
        </section>
      )}
    </div>
  );
}

export default VideoAnalysis;
