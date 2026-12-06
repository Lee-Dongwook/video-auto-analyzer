import { useMutation, useQueryClient } from "@tanstack/react-query";

import { timelineApi } from "../api/timeline-api";
import type {
  AddClipRequest,
  AddTrackRequest,
  CreateTimelineFromScenesRequest,
  CreateTimelineRequest,
  MoveClipRequest,
  Timeline,
} from "../api/types";
import { timelineKeys } from "./use-timeline-queries";

export function useCreateTimeline() {
  return useMutation({
    mutationFn: (request: CreateTimelineRequest) => timelineApi.create(request),
  });
}

export function useCreateTimelineFromScenes() {
  return useMutation({
    mutationFn: (request: CreateTimelineFromScenesRequest) =>
      timelineApi.createFromScenes(request),
  });
}

export function useUpdateTimeline() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      timelineId,
      timeline,
    }: {
      timelineId: string;
      timeline: Timeline;
    }) => timelineApi.update(timelineId, timeline),

    onSuccess: (timeline) => {
      queryClient.setQueryData(timelineKeys.detail(timeline.id), timeline);
    },
  });
}

export function useDeleteTimeline() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (timelineId: string) => timelineApi.delete(timelineId),

    onSuccess: (_, timelineId) => {
      queryClient.removeQueries({
        queryKey: timelineKeys.detail(timelineId),
      });
    },
  });
}

export function useAddTrack() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      timelineId,
      request,
    }: {
      timelineId: string;
      request: AddTrackRequest;
    }) => timelineApi.addTrack(timelineId, request),

    onSuccess: (timeline) => {
      queryClient.setQueryData(timelineKeys.detail(timeline.id), timeline);
    },
  });
}

export function useAddClip() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      timelineId,
      trackId,
      request,
    }: {
      timelineId: string;
      trackId: string;
      request: AddClipRequest;
    }) => timelineApi.addClip(timelineId, trackId, request),

    onSuccess: (timeline) => {
      queryClient.setQueryData(timelineKeys.detail(timeline.id), timeline);
    },
  });
}

export function useRemoveClip() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      timelineId,
      trackId,
      clipId,
    }: {
      timelineId: string;
      trackId: string;
      clipId: string;
    }) => timelineApi.removeClip(timelineId, trackId, clipId),

    onSuccess: (timeline) => {
      queryClient.setQueryData(timelineKeys.detail(timeline.id), timeline);
    },
  });
}

export function useMoveClip() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      timelineId,
      trackId,
      clipId,
      request,
    }: {
      timelineId: string;
      trackId: string;
      clipId: string;
      request: MoveClipRequest;
    }) => timelineApi.moveClip(timelineId, trackId, clipId, request),

    onSuccess: (timeline) => {
      queryClient.setQueryData(timelineKeys.detail(timeline.id), timeline);
    },
  });
}
