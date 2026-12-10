
from app.domains.video.context.schemas import UnifiedVideoContext
from app.domains.video.schemas import VideoIntelligenceResponse

from app.domains.video.editing.schemas import (
    EditingPlan,
    EditingSegment,
    EditingInstruction,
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

    def _select_events(
        self,
        intelligence: VideoIntelligenceResponse,
        strategy: EditingStrategy,
    ) -> list:
        events = list(intelligence.temporal_events)
        
        if not events:
            return []
        
        can_reorder = (
            strategy.allow_reordering
            and not strategy.preserve_narrative
        )

        if not can_reorder:
            return sorted(
                events,
                key=lambda event: event.start_seconds,
            )

        if strategy.prioritize_hook:
            hook_event = self._select_hook_event(events)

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
            
            return [hook_event, *remaining_events]
        
        if strategy.prioritize_highlights:
            events.sort(
                key=lambda event: (
                    -event.importance,
                    event.start_seconds,
               )
            )
        else:
            events.sort(
                key=lambda event: event.start_seconds
            )

        return events

    def _build_segments(
        self,
        video_context: UnifiedVideoContext,
        selected_events: list,
        strategy: EditingStrategy,
    ) -> list[EditingSegment]:
        segments = []

        for index, event in enumerate(selected_events):
            matching_scene = next(
                (
                    scene
                    for scene in video_context.timeline
                    if (
                        event.start_seconds < scene.end_seconds
                        and event.end_seconds > scene.start_seconds
                    )
                ),
                None,
            )


            if matching_scene is None:
                continue

            start = max(
                event.start_seconds,
                matching_scene.start_seconds,
            )

            end = min(
                event.end_seconds,
                matching_scene.end_seconds,
            )


            if end <= start:
                continue

            if strategy.max_segment_duration is not None:
                end = min(
                    end,
                    start + strategy.max_segment_duration,
                )

            
            instructions = self._build_instructions(
                event=event,
                start=start,
                end=end,
                strategy=strategy,
            )

            segments.append(
                EditingSegment(
                    segment_id=f"segment-{len(segments) + 1}",
                    source_start_seconds=start,
                    source_end_seconds=end,
                    sequence_order=len(segments),
                    title=event.title,
                    description=event.description,
                    related_event_titles=[event.title],
                    selection_reason=(
                        "Selected as the opening hook based on event importance"
                        if strategy.prioritize_hook and index == 0
                        else (
                            f"Selected based on event importance "
                            f"({event.importance} / 5)"
                        )
                    ),
                    instructions=instructions,
                )
            )
        
        if strategy.preserve_narrative:
            segments.sort(
                key=lambda segment: segment.source_start_seconds
            )

        for index, segment in enumerate(segments):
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

        selected_events = self._select_events(
            intelligence=intelligence,
            strategy=strategy,
        )

        segments = self._build_segments(
            video_context=video_context,
            selected_events=selected_events,
            strategy=strategy,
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
