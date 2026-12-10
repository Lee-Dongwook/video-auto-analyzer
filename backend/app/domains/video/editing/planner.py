
from app.domains.video.context.schemas import UnifiedVideoContext
from app.domains.video.schemas import VideoIntelligenceResponse

from app.domains.video.editing.schemas import (
    EditingPlan,
    EditingSegment,
    EditingInstruction,
    CaptionCue,
)
from app.domains.video.editing.strategies import (
    EditingStrategy,
    get_editing_strategy,
)


class EditingPlanner:

    def _select_hook_event(self, events: list):
        if not events:
            return None

        return max(
            events,
            key=lambda event: (
                event.importance,
                -event.start_seconds,
            ),
        )

    def _get_event_duration(self, event) -> float:
        return event.end_seconds - event.start_seconds

    def _get_overlap_ratio(self, event_a, event_b) -> float:
        overlap_start = max(
            event_a.start_seconds,
            event_b.start_seconds,
        )
        overlap_end = min(
            event_a.end_seconds,
            event_b.end_seconds,
        )

        overlap_duration = max(
            0.0,
            overlap_end - overlap_start,
        )

        shorter_duration = min(
            self._get_event_duration(event_a),
            self._get_event_duration(event_b),
        )

        if shorter_duration <= 0:
            return 0.0

        return overlap_duration / shorter_duration

    def _remove_overlapping_events(
        self,
        events: list,
        strategy: EditingStrategy,
    ) -> list:
        if strategy.preserve_narrative:
            candidates = sorted(
                events,
                key=lambda event: (
                    event.start_seconds,
                    -event.importance,
                ),
            )
        else:
            candidates = sorted(
                events,
                key=lambda event: (
                    -event.importance,
                    event.start_seconds,
                ),
            )

        selected = []

        for candidate in candidates:
            is_duplicate = any(
                self._get_overlap_ratio(candidate, existing) >= 0.5
                for existing in selected
            )

            if not is_duplicate:
                selected.append(candidate)

        return selected

    def _select_events_within_duration(
        self,
        events: list,
        strategy: EditingStrategy,
        hook_event=None,
    ) -> list:
        max_duration = strategy.target_duration_max

        selected = []
        total_duration = 0.0

        if hook_event is not None:
            hook_duration = self._get_event_duration(hook_event)

            if 0 < hook_duration <= max_duration:
                selected.append(hook_event)
                total_duration += hook_duration

        for event in events:
            if event is hook_event:
                continue

            event_duration = self._get_event_duration(event)

            if event_duration <= 0:
                continue

            if total_duration + event_duration > max_duration:
                continue

            selected.append(event)
            total_duration += event_duration

        return selected

    def _order_selected_events(
        self,
        events: list,
        strategy: EditingStrategy,
        hook_event=None,
    ) -> list:
        can_reorder = (
            strategy.allow_reordering
            and not strategy.preserve_narrative
        )

        if not can_reorder:
            return sorted(
                events,
                key=lambda event: event.start_seconds,
            )

        remaining_events = [
            event
            for event in events
            if event is not hook_event
        ]

        if strategy.prioritize_highlights:
            remaining_events.sort(
                key=lambda event: (
                    -event.importance,
                    event.start_seconds,
                )
            )
        else:
            remaining_events.sort(
                key=lambda event: event.start_seconds
            )

        if hook_event is not None and hook_event in events:
            return [hook_event, *remaining_events]

        return remaining_events

    def _select_events(
        self,
        intelligence: VideoIntelligenceResponse,
        strategy: EditingStrategy,
    ) -> tuple[list, object | None]:
        events = list(intelligence.temporal_events)

        if not events:
            return [], None

        candidates = self._remove_overlapping_events(
            events=events,
            strategy=strategy,
        )

        can_reorder = (
            strategy.allow_reordering
            and not strategy.preserve_narrative
        )

        hook_event = None

        if strategy.prioritize_hook and can_reorder:
            hook_event = self._select_hook_event(candidates)

        selected_events = self._select_events_within_duration(
            events=candidates,
            strategy=strategy,
            hook_event=hook_event,
        )

        # 최대 길이 제한으로 Hook이 제외된 경우 실제 Hook 정보도 제거한다.
        if hook_event not in selected_events:
            hook_event = None

        ordered_events = self._order_selected_events(
            events=selected_events,
            strategy=strategy,
            hook_event=hook_event,
        )

        return ordered_events, hook_event

    def _build_segments(
        self,
        video_context: UnifiedVideoContext,
        selected_events: list,
        strategy: EditingStrategy,
        hook_event=None,
    ) -> list[EditingSegment]:
        segments = []

        for event in selected_events:
            matching_scenes = [
                scene
                for scene in video_context.timeline
                if (
                    event.start_seconds < scene.end_seconds
                    and event.end_seconds > scene.start_seconds
                )
            ]

            for scene in matching_scenes:
                start = max(
                    event.start_seconds,
                    scene.start_seconds,
                )
                end = min(
                    event.end_seconds,
                    scene.end_seconds,
                )

                if end <= start:
                    continue

                # Scene 경계를 유지하면서 최대 Segment 길이 단위로 분할한다.
                max_segment_duration = strategy.max_segment_duration

                if max_segment_duration is None:
                    max_segment_duration = end - start

                if max_segment_duration <= 0:
                    continue

                cursor = start

                while cursor < end:
                    segment_end = min(
                        cursor + max_segment_duration,
                        end,
                    )

                    if segment_end <= cursor:
                        break

                    instructions = self._build_instructions(
                        event=event,
                        start=cursor,
                        end=segment_end,
                        strategy=strategy,
                    )

                    segments.append(
                        EditingSegment(
                            segment_id=f"segment-{len(segments) + 1}",
                            source_start_seconds=cursor,
                            source_end_seconds=segment_end,
                            sequence_order=len(segments),
                            title=event.title,
                            description=event.description,
                            related_event_titles=[event.title],
                            selection_reason=(
                                "Selected as the opening hook based on event importance"
                                if event is hook_event
                                else (
                                    f"Selected based on event importance "
                                    f"({event.importance} / 5)"
                                )
                            ),
                            instructions=instructions,
                            captions=self._build_captions(
                                video_context=video_context,
                                start_seconds=cursor,
                                end_seconds=segment_end,
                            ),
                        )
                    )

                    cursor = segment_end

        if strategy.preserve_narrative:
            segments.sort(
                key=lambda segment: (
                    segment.source_start_seconds,
                    segment.source_end_seconds,
                )
            )

        # 최종 순서 기준으로 ID와 sequence_order를 다시 부여한다.
        for index, segment in enumerate(segments):
            segment.segment_id = f"segment-{index + 1}"
            segment.sequence_order = index

        return segments

    def _build_instructions(
        self,
        event,
        start: float,
        end: float,
        strategy: EditingStrategy,
    ) -> list[EditingInstruction]:

        instructions = [
            EditingInstruction(
                instruction_type="highlight",
                description="Emphasize this key event.",
                start_seconds=start,
                end_seconds=end,
                parameters={
                    "importance": event.importance,
                },
            )
        ]

        if strategy.caption_density != "low":
            instructions.append(
                EditingInstruction(
                    instruction_type="caption",
                    description="Add captions for this segment.",
                    start_seconds=start,
                    end_seconds=end,
                    parameters={
                        "density": strategy.caption_density,
                    },
                )
            )

        return instructions
    
    def _build_captions(
        self,
        video_context: UnifiedVideoContext,
        start_seconds: float,
        end_seconds: float,
    ) -> list[CaptionCue]:
        captions = []
        seen = set()

        for scene in video_context.timeline:
            for transcript in scene.transcript_segments:
                if (
                    transcript.start_seconds < end_seconds
                    and transcript.end_seconds > start_seconds
                ):
                    caption_start = max(
                        transcript.start_seconds,
                        start_seconds,
                    )

                    caption_end = min(
                        transcript.end_seconds,
                        end_seconds,
                    )

                    key = (
                        transcript.start_seconds,
                        transcript.end_seconds,
                        transcript.text
                    )

                    if key in seen:
                        continue
                    
                    seen.add(key)

                    captions.append(
                        CaptionCue(
                            text=transcript.text,
                            start_seconds=caption_start,
                            end_seconds=caption_end,
                        )
                    )
        return sorted(
            captions,
            key=lambda caption: caption.start_seconds,
        )

    def _describe_strategy(
        self,
        strategy: EditingStrategy,
    ) -> str:
        return (
            f"{strategy.editing_format} editing strategy: "
            f"prioritize_hook={strategy.prioritize_hook}, "
            f"preserve_narrative={strategy.preserve_narrative}, "
            f"prioritize_highlights={strategy.prioritize_highlights}"
        )

    def plan(
        self,
        video_context: UnifiedVideoContext,
        intelligence: VideoIntelligenceResponse,
        editing_format: str,
    ) -> EditingPlan:
        strategy = get_editing_strategy(editing_format)

        selected_events, hook_event = self._select_events(
            intelligence=intelligence,
            strategy=strategy,
        )

        segments = self._build_segments(
            video_context=video_context,
            selected_events=selected_events,
            strategy=strategy,
            hook_event=hook_event,
        )

        return EditingPlan(
            video_id=video_context.video_id,
            editing_format=editing_format,
            title=intelligence.main_topic,
            overall_strategy=self._describe_strategy(strategy),
            target_duration_seconds=sum(
                segment.source_end_seconds
                - segment.source_start_seconds
                for segment in segments
            ),
            segments=segments,
        )
