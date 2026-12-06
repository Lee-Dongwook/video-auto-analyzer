import type {
  AddClipRequest,
  AddTrackRequest,
  CreateTimelineFromScenesRequest,
  CreateTimelineRequest,
  MoveClipRequest,
  Timeline,
} from "@/entities/timeline/api/types";

import { mockTimeline } from "../data/timeline";
import {
  clone,
  createMockId,
  delay,
  MOCK_PROJECT_ID,
  MOCK_VIDEO_ID,
  MOCK_TIMELINE_ID,
} from "../utils";

const timelines = new Map<string, Timeline>();

timelines.set(MOCK_TIMELINE_ID, clone(mockTimeline));

function getTimelineOrThrow(timelineId: string): Timeline {
  const timeline = timelines.get(timelineId);

  if (!timeline) {
    throw new Error("Timeline not found");
  }

  return timeline;
}

function saveTimeline(timeline: Timeline): Timeline {
  timelines.set(timeline.id, clone(timeline));
  return clone(timeline);
}

export const mockTimelineApi = {
  async create(request: CreateTimelineRequest): Promise<Timeline> {
    await delay();

    const timeline: Timeline = {
      id: request.id ?? createMockId(),
      project_id: request.project_id,
      name: request.name ?? "Untitled Timeline",
      tracks: clone(request.tracks ?? []),
    };

    return saveTimeline(timeline);
  },

  async createFromScenes(
    request: CreateTimelineFromScenesRequest,
  ): Promise<Timeline> {
    await delay(500);

    const timeline = clone(mockTimeline);

    timeline.id = createMockId();
    timeline.project_id = request.project_id;
    timeline.name = request.name ?? "Scene-based Timeline";

    timeline.tracks.forEach((track) => {
      track.clips.forEach((clip) => {
        clip.id = createMockId();
        clip.source_video_id = request.source_video_id;
      });
    });

    return saveTimeline(timeline);
  },

  async get(timelineId: string): Promise<Timeline> {
    await delay();
    return clone(getTimelineOrThrow(timelineId));
  },

  async update(
    timelineId: string,
    updatedTimeline: Timeline,
  ): Promise<Timeline> {
    await delay();

    if (timelineId !== updatedTimeline.id) {
      throw new Error("Timeline ID mismatch");
    }

    getTimelineOrThrow(timelineId);

    return saveTimeline(updatedTimeline);
  },

  async delete(timelineId: string): Promise<void> {
    await delay();

    if (!timelines.has(timelineId)) {
      throw new Error("Timeline not found");
    }

    timelines.delete(timelineId);
  },

  async addTrack(
    timelineId: string,
    request: AddTrackRequest,
  ): Promise<Timeline> {
    await delay();

    const timeline = clone(getTimelineOrThrow(timelineId));

    timeline.tracks.push({
      id: createMockId(),
      name: request.name,
      type: request.type,
      clips: [],
    });

    return saveTimeline(timeline);
  },

  async addClip(
    timelineId: string,
    trackId: string,
    request: AddClipRequest,
  ): Promise<Timeline> {
    await delay();

    const timeline = clone(getTimelineOrThrow(timelineId));
    const track = timeline.tracks.find((item) => item.id === trackId);

    if (!track) {
      throw new Error("Track not found");
    }

    if (track.type !== request.type) {
      throw new Error("Clip type must match track type");
    }

    track.clips.push({
      id: request.id ?? createMockId(),
      source_video_id: request.source_video_id,
      source_start: request.source_start,
      source_end: request.source_end,
      timeline_start: request.timeline_start,
      type: request.type,
    });

    return saveTimeline(timeline);
  },

  async removeClip(
    timelineId: string,
    trackId: string,
    clipId: string,
  ): Promise<Timeline> {
    await delay();

    const timeline = clone(getTimelineOrThrow(timelineId));
    const track = timeline.tracks.find((item) => item.id === trackId);

    if (!track) {
      throw new Error("Track not found");
    }

    track.clips = track.clips.filter((clip) => clip.id !== clipId);

    return saveTimeline(timeline);
  },

  async moveClip(
    timelineId: string,
    trackId: string,
    clipId: string,
    request: MoveClipRequest,
  ): Promise<Timeline> {
    await delay();

    const timeline = clone(getTimelineOrThrow(timelineId));
    const track = timeline.tracks.find((item) => item.id === trackId);

    if (!track) {
      throw new Error("Track not found");
    }

    const clip = track.clips.find((item) => item.id === clipId);

    if (!clip) {
      throw new Error("Clip not found");
    }

    if (request.timeline_start < 0) {
      throw new Error("Timeline position cannot be negative");
    }

    clip.timeline_start = request.timeline_start;

    return saveTimeline(timeline);
  },
};
