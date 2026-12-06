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

  const sectionClass = "rounded-xl border border-border bg-white p-6 shadow-sm";

  const resultCardClass = "rounded-lg border border-border bg-surface p-4";

  const actionButtonClass =
    "rounded-lg border border-border bg-white px-4 py-3 text-left transition-colors hover:border-blue-300 hover:bg-blue-50 disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:border-border disabled:hover:bg-white";

  const mutedTextClass = "text-muted-foreground";

  return (
    <div className="space-y-6">
      {/* Video Metadata */}
      <section className={sectionClass}>
        <div className="mb-5">
          <h3 className="text-lg font-semibold text-foreground">
            Video Metadata
          </h3>

          <p className={`mt-1 text-sm ${mutedTextClass}`}>
            Technical information extracted from the source video.
          </p>
        </div>

        {metadataQuery.isPending && (
          <p className={`text-sm ${mutedTextClass}`}>Loading metadata...</p>
        )}

        {metadataQuery.isError && (
          <p className="text-sm text-red-600">{metadataQuery.error.message}</p>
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
              <div
                key={item.label}
                className="rounded-lg border border-border bg-surface p-4"
              >
                <p className={`text-xs ${mutedTextClass}`}>{item.label}</p>

                <p className="mt-2 text-sm font-medium text-foreground">
                  {item.value}
                </p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Analysis Pipeline */}
      <section className={sectionClass}>
        <div className="mb-5">
          <h3 className="text-lg font-semibold text-foreground">
            Video Analysis Pipeline
          </h3>

          <p className={`mt-1 text-sm ${mutedTextClass}`}>
            Extract scenes, visual information, audio transcripts, and video
            intelligence.
          </p>
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <button
            type="button"
            onClick={handleDetectScenes}
            disabled={isAnalyzing}
            className={actionButtonClass}
          >
            <p className="text-sm font-semibold text-foreground">
              {detectScenesMutation.isPending
                ? "Detecting Scenes..."
                : "1. Scene Detection"}
            </p>

            <p className={`mt-1 text-xs ${mutedTextClass}`}>
              Detect scene boundaries and extract keyframes.
            </p>
          </button>

          <button
            type="button"
            onClick={handleAnalyzeVisuals}
            disabled={!sceneResult || isAnalyzing}
            className={actionButtonClass}
          >
            <p className="text-sm font-semibold text-foreground">
              {analyzeVisualsMutation.isPending
                ? "Analyzing Visuals..."
                : "2. Visual Analysis"}
            </p>

            <p className={`mt-1 text-xs ${mutedTextClass}`}>
              Analyze objects, actions, mood, and scene descriptions.
            </p>
          </button>

          <button
            type="button"
            onClick={handleAnalyzeAudio}
            disabled={!sceneResult || isAnalyzing}
            className={actionButtonClass}
          >
            <p className="text-sm font-semibold text-foreground">
              {analyzeAudioMutation.isPending
                ? "Analyzing Audio..."
                : "2. Audio Analysis"}
            </p>

            <p className={`mt-1 text-xs ${mutedTextClass}`}>
              Extract speech, language, and transcript segments.
            </p>
          </button>

          <button
            type="button"
            onClick={handleAnalyzeIntelligence}
            disabled={!visualResult || !audioResult || isAnalyzing}
            className={actionButtonClass}
          >
            <p className="text-sm font-semibold text-foreground">
              {analyzeIntelligenceMutation.isPending
                ? "Analyzing Intelligence..."
                : "3. Intelligence Analysis"}
            </p>

            <p className={`mt-1 text-xs ${mutedTextClass}`}>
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
              <p key={index} className="mt-3 text-sm text-red-600">
                {mutation.error instanceof Error
                  ? mutation.error.message
                  : "Analysis failed."}
              </p>
            ),
        )}
      </section>

      {/* Scene Results */}
      {sceneResult && (
        <section className={sectionClass}>
          <h3 className="text-lg font-semibold text-foreground">
            Detected Scenes ({sceneResult.scene_count})
          </h3>

          <div className="mt-4 space-y-3">
            {sceneResult.scenes.map((scene) => (
              <div key={scene.scene_number} className={resultCardClass}>
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium text-foreground">
                    Scene {scene.scene_number}
                  </p>

                  <span className={`text-xs ${mutedTextClass}`}>
                    {scene.duration_seconds.toFixed(2)}s
                  </span>
                </div>

                <p className={`mt-2 text-xs ${mutedTextClass}`}>
                  {formatTime(scene.start_seconds)} -{" "}
                  {formatTime(scene.end_seconds)}
                </p>

                <p className="mt-2 break-all font-mono text-xs text-gray-500">
                  {scene.keyframe_filename}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Visual Analysis Results */}
      {visualResult && (
        <section className={sectionClass}>
          <h3 className="text-lg font-semibold text-foreground">
            Visual Analysis ({visualResult.scene_count})
          </h3>

          <div className="mt-4 space-y-4">
            {visualResult.scenes.map((scene) => (
              <div key={scene.scene_number} className={resultCardClass}>
                <p className="text-sm font-semibold text-foreground">
                  Scene {scene.scene_number}
                </p>

                <p className="mt-2 text-sm leading-6 text-gray-700">
                  {scene.analysis.description}
                </p>

                {[
                  { label: "Objects", values: scene.analysis.objects },
                  { label: "Actions", values: scene.analysis.actions },
                  { label: "Mood", values: scene.analysis.mood },
                  { label: "Tags", values: scene.analysis.tags },
                ].map((group) => (
                  <div key={group.label} className="mt-3">
                    <p className={`text-xs font-medium ${mutedTextClass}`}>
                      {group.label}
                    </p>

                    <p className="mt-1 text-sm text-gray-700">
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

      {/* Audio Analysis Results */}
      {audioResult && (
        <section className={sectionClass}>
          <h3 className="text-lg font-semibold text-foreground">
            Audio Analysis
          </h3>

          <div className={`mt-4 ${resultCardClass}`}>
            <p className={`text-xs ${mutedTextClass}`}>Detected Language</p>

            <p className="mt-1 text-sm font-medium text-foreground">
              {audioResult.language ?? "Unknown"}
              {audioResult.language_probability !== null &&
                ` (${(audioResult.language_probability * 100).toFixed(1)}%)`}
            </p>

            <p className={`mt-4 text-xs ${mutedTextClass}`}>Full Transcript</p>

            <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-gray-700">
              {audioResult.transcript || "No transcript available."}
            </p>
          </div>

          <div className="mt-4 space-y-2">
            {audioResult.segments.map((segment, index) => (
              <div
                key={`${segment.start_seconds}-${index}`}
                className="flex gap-4 rounded-lg border border-border bg-surface p-3"
              >
                <span
                  className={`shrink-0 font-mono text-xs ${mutedTextClass}`}
                >
                  {formatTime(segment.start_seconds)}
                </span>

                <p className="text-sm text-gray-700">{segment.text}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Intelligence Results */}
      {intelligenceResult && (
        <section className={sectionClass}>
          <h3 className="text-lg font-semibold text-foreground">
            Video Intelligence
          </h3>

          <div className={`mt-4 ${resultCardClass}`}>
            <p className={`text-xs ${mutedTextClass}`}>Summary</p>

            <p className="mt-2 text-sm leading-6 text-gray-700">
              {intelligenceResult.summary}
            </p>

            <p className={`mt-4 text-xs ${mutedTextClass}`}>Main Topic</p>

            <p className="mt-1 text-sm font-medium text-foreground">
              {intelligenceResult.main_topic}
            </p>
          </div>

          {[
            {
              label: "Key Events",
              values: intelligenceResult.key_events,
            },
            {
              label: "Overall Mood",
              values: intelligenceResult.overall_mood,
            },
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
              <h4 className="text-sm font-semibold text-foreground">
                {group.label}
              </h4>

              <ul className="mt-2 list-inside list-disc space-y-1 text-sm text-gray-700">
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
