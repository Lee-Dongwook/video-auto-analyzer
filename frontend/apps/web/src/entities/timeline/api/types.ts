export type TrackType = "video" | "audio";
export type ClipType = "video" | "audio";

export interface Clip {
  id: string;
  source_video_id: string;
  source_start: number;
  source_end: number;
  timeline_start: number;
  type: ClipType;
}

export interface Track {
  id: string;
  name: string;
  type: TrackType;
  clips: Clip[];
}

export interface Timeline {
  id: string;
  project_id: string;
  name: string;
  tracks: Track[];
}

export interface CreateTimelineFromScenesRequest {
  project_id: string;
  source_video_id: string;
  name?: string;
}

export interface CreateTimelineRequest {
  id?: string;
  project_id: string;
  name?: string;
  tracks?: Track[];
}

export interface AddTrackRequest {
  name: string;
  type: TrackType;
}

export interface AddClipRequest {
  id?: string;
  source_video_id: string;
  source_start: number;
  source_end: number;
  timeline_start: number;
  type: ClipType;
}

export interface MoveClipRequest {
  timeline_start: number;
}
