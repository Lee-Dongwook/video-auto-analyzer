import { apiClient } from "@/shared/api/client";
import { env } from "@/shared/config/env";
import { mockTimelineApi } from "@/shared/mock/services/mock-timeline-api";

import type {
  AddClipRequest,
  AddTrackRequest,
  CreateTimelineFromScenesRequest,
  CreateTimelineRequest,
  MoveClipRequest,
  Timeline,
} from "./types";

export const timelineApi = {
  create(request: CreateTimelineRequest): Promise<Timeline> {
    if (env.useMock) return mockTimelineApi.create(request);

    return apiClient("/timelines", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
  },

  createFromScenes(
    request: CreateTimelineFromScenesRequest,
  ): Promise<Timeline> {
    if (env.useMock) return mockTimelineApi.createFromScenes(request);

    return apiClient("/timelines/from-scenes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
  },

  get(timelineId: string): Promise<Timeline> {
    if (env.useMock) return mockTimelineApi.get(timelineId);

    return apiClient(`/timelines/${timelineId}`);
  },

  update(timelineId: string, timeline: Timeline): Promise<Timeline> {
    if (env.useMock) {
      return mockTimelineApi.update(timelineId, timeline);
    }

    return apiClient(`/timelines/${timelineId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(timeline),
    });
  },

  delete(timelineId: string): Promise<void> {
    if (env.useMock) return mockTimelineApi.delete(timelineId);

    return apiClient(`/timelines/${timelineId}`, {
      method: "DELETE",
    });
  },

  addTrack(timelineId: string, request: AddTrackRequest): Promise<Timeline> {
    if (env.useMock) {
      return mockTimelineApi.addTrack(timelineId, request);
    }

    return apiClient(`/timelines/${timelineId}/tracks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
  },

  addClip(
    timelineId: string,
    trackId: string,
    request: AddClipRequest,
  ): Promise<Timeline> {
    if (env.useMock) {
      return mockTimelineApi.addClip(timelineId, trackId, request);
    }

    return apiClient(`/timelines/${timelineId}/tracks/${trackId}/clips`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
  },

  removeClip(
    timelineId: string,
    trackId: string,
    clipId: string,
  ): Promise<Timeline> {
    if (env.useMock) {
      return mockTimelineApi.removeClip(timelineId, trackId, clipId);
    }

    return apiClient(
      `/timelines/${timelineId}/tracks/${trackId}/clips/${clipId}`,
      { method: "DELETE" },
    );
  },

  moveClip(
    timelineId: string,
    trackId: string,
    clipId: string,
    request: MoveClipRequest,
  ): Promise<Timeline> {
    if (env.useMock) {
      return mockTimelineApi.moveClip(timelineId, trackId, clipId, request);
    }

    return apiClient(
      `/timelines/${timelineId}/tracks/${trackId}/clips/${clipId}/move`,
      {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(request),
      },
    );
  },
};
