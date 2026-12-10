
import pytest

from app.domains.video.context.schemas import UnifiedVideoContext
from app.domains.video.editing.schemas import (
    EditingPlan,
    EditingSegment,
    EditingInstruction,
)
from app.domains.video.editing.validator import EditingPlanValidator


@pytest.fixture
def video_context():
    return UnifiedVideoContext(
        video_id="test-video",
        duration_seconds=30.0,
        timeline=[],
    )


@pytest.fixture
def valid_plan():
    return EditingPlan(
        video_id="test-video",
        editing_format="shorts",
        title="Test Video",
        overall_strategy="Highlight-focused editing",
        target_duration_seconds=5.0,
        segments=[
            EditingSegment(
                segment_id="segment-1",
                source_start_seconds=2.0,
                source_end_seconds=7.0,
                sequence_order=0,
                title="Main Event",
                description="Important event",
                selection_reason="High importance",
                instructions=[
                    EditingInstruction(
                        instruction_type="highlight",
                        description="Highlight event",
                        start_seconds=2.0,
                        end_seconds=7.0,
                        parameters={
                            "importance": 4,
                        },
                    )
                ],
            )
        ],
    )


def test_valid_plan(video_context, valid_plan):
    EditingPlanValidator().validate(
        valid_plan,
        video_context,
    )


def test_rejects_mismatched_video_id(video_context, valid_plan):
    valid_plan.video_id = "another-video"

    with pytest.raises(ValueError, match="video_id"):
        EditingPlanValidator().validate(
            valid_plan,
            video_context,
        )


def test_rejects_segment_exceeding_video_duration(
    video_context,
    valid_plan,
):
    valid_plan.segments[0].source_end_seconds = 31.0

    with pytest.raises(ValueError, match="video duration"):
        EditingPlanValidator().validate(
            valid_plan,
            video_context,
        )


def test_rejects_duplicate_sequence_order(
    video_context,
    valid_plan,
):
    second_segment = valid_plan.segments[0].model_copy(
        update={
            "segment_id": "segment-2",
            "sequence_order": 0,
            "source_start_seconds": 10.0,
            "source_end_seconds": 15.0,
        }
    )

    valid_plan.segments.append(second_segment)
    valid_plan.target_duration_seconds = 10.0

    with pytest.raises(ValueError, match="sequence_order"):
        EditingPlanValidator().validate(
            valid_plan,
            video_context,
        )


def test_rejects_instruction_outside_segment(
    video_context,
    valid_plan,
):
    valid_plan.segments[0].instructions[0].end_seconds = 8.0

    with pytest.raises(ValueError, match="Instruction"):
        EditingPlanValidator().validate(
            valid_plan,
            video_context,
        )


def test_rejects_incorrect_target_duration(
    video_context,
    valid_plan,
):
    valid_plan.target_duration_seconds = 10.0

    with pytest.raises(ValueError, match="Target duration"):
        EditingPlanValidator().validate(
            valid_plan,
            video_context,
        )
