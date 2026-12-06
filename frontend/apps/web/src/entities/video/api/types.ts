export interface VideoUploadResponse {
  video_id: string;
  filename: string;
  content_type: string;
  size: number;
  status: string;
}

export interface VideoMetadata {
  video_id: string;
  duration_seconds: number;
  width: number;
  height: number;
  fps: number;
  frame_count: number;
  video_codec: string;
  has_audio: boolean;
}

export interface Scene {
  scene_number: number;
  start_seconds: number;
  end_seconds: number;
  duration_seconds: number;
  keyframe_filename: string;
}

export interface SceneDetectionResponse {
  video_id: string;
  scene_count: number;
  scenes: Scene[];
}

export interface SceneVisualAnalysis {
  description: string;
  objects: string[];
  actions: string[];
  mood: string[];
  tags: string[];
}

export interface SceneAnalysis {
  scene_number: number;
  start_seconds: number;
  end_seconds: number;
  keyframe_filename: string;
  analysis: SceneVisualAnalysis;
}

export interface VideoVisualAnalysisResponse {
  video_id: string;
  scene_count: number;
  scenes: SceneAnalysis[];
}

export interface TranscriptSegment {
  start_seconds: number;
  end_seconds: number;
  text: string;
}

export interface AudioAnalysisResponse {
  video_id: string;
  language: string | null;
  language_probability: number | null;
  transcript: string;
  segments: TranscriptSegment[];
}

export interface VideoTimelineItem {
  start_seconds: number;
  end_seconds: number;
  visual_description: string | null;
  objects: string[];
  actions: string[];
  mood: string[];
  transcript: string;
}

export interface VideoContextResponse {
  video_id: string;
  duration_seconds: number;
  language: string | null;
  timeline: VideoTimelineItem[];
}

export interface VideoIntelligenceResponse {
  video_id: string;
  summary: string;
  main_topic: string;
  key_events: string[];
  overall_mood: string[];
  target_audience: string[];
  content_potential: string[];
  suggested_formats: string[];
}
