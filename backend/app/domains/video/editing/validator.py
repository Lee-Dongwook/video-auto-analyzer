from app.domains.video.context.schemas import UnifiedVideoContext
from app.domains.video.editing.schemas import EditingPlan


class EditingPlanValidator:

    def validate(
        self,
        plan: EditingPlan,
        video_context: UnifiedVideoContext,
    ) -> None:
        self._validate_video_id(plan, video_context)
        self._validate_segments(plan, video_context)
        self._validate_sequence_order(plan)
        self._validate_instructions(plan)
        self._validate_target_duration(plan)
    
    def _validate_video_id(self, plan, video_context) -> None:
        if plan.video_id != video_context.video_id:
            raise ValueError(
                "Editing plan video_id does not match video context."
            )
    
    def _validate_segments(self, plan, video_context) -> None:
        for segment in plan.segments:
            if segment.source_end_seconds > video_context.duration_seconds:
                raise ValueError(
                    f"Segment exceeds video duration: {segment.segment_id}"
                )
            
            if segment.source_end_seconds <= segment.source_start_seconds:
                raise ValueError(
                    f"Invalid source time range: {segment.segment_id}"
                )
    
    def _validate_sequence_order(self, plan) -> None:
        orders = [
            segment.sequence_order
            for segment in plan.segments
        ]

        expected_orders = list(range(len(plan.segments)))
        
        if sorted(orders) != expected_orders:
            raise ValueError(
                "Segment sequence_order must be unique and contiguous "
                "starting from 0."
            )
    
    def _validate_instructions(self, plan) -> None:
        for segment in plan.segments:
            for instruction in segment.instructions:
                if (
                    instruction.start_seconds
                    < segment.source_start_seconds
                    or instruction.end_seconds
                    > segment.source_end_seconds
                ):
                    raise ValueError(
                        f"Instruction exceeds segment range: "
                        f"{segment.segment_id}"
                    )
    
    def _validate_target_duration(self, plan) -> None:
        actual_duration = sum(
            segment.source_end_seconds - segment.source_start_seconds
            for segment in plan.segments
        )

        if abs(
            actual_duration - plan.target_duration_seconds
        ) > 0.001:
            raise ValueError(
                "Target duration does not match total segment duration. "
                f"Expected {actual_duration}, "
                f"got {plan.target_duration_seconds}."
            )
        
        
