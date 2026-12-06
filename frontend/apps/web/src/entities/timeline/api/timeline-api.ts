import { apiClient } from "@/shared/api/client";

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
    return apiClient("/timelines", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });
  },

  createFromScenes(
    request: CreateTimelineFromScenesRequest,
  ): Promise<Timeline> {
    return apiClient("/timelines/from-scenes", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });
  },

  get(timelineId: string): Promise<Timeline> {
    return apiClient(`/timelines/${timelineId}`);
  },

  update(timelineId: string, timeline: Timeline): Promise<Timeline> {
    return apiClient(`/timelines/${timelineId}`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(timeline),
    });
  },

  delete(timelineId: string): Promise<void> {
    return apiClient(`/timelines/${timelineId}`, {
      method: "DELETE",
    });
  },

  addTrack(timelineId: string, request: AddTrackRequest): Promise<Timeline> {
    return apiClient(`/timelines/${timelineId}/tracks`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });
  },

  addClip(
    timelineId: string,
    trackId: string,
    request: AddClipRequest,
  ): Promise<Timeline> {
    return apiClient(`/timelines/${timelineId}/tracks/${trackId}/clips`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });
  },

  removeClip(
    timelineId: string,
    trackId: string,
    clipId: string,
  ): Promise<Timeline> {
    return apiClient(
      `/timelines/${timelineId}/tracks/${trackId}/clips/${clipId}`,
      {
        method: "DELETE",
      },
    );
  },

  moveClip(
    timelineId: string,
    trackId: string,
    clipId: string,
    request: MoveClipRequest,
  ): Promise<Timeline> {
    return apiClient(
      `/timelines/${timelineId}/tracks/${trackId}/clips/${clipId}/move`,
      {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(request),
      },
    );
  },
};
