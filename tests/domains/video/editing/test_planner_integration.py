from dataclasses import replace
import pytest

from app.domains.video.context.schemas import (
    EvidenceReference,
    UnifiedVideoContext,
    VideoContextSegment,
    VisualContext,
)
from app.domains.video.editing.planner import EditingPlanner
from app.domains.video.editing.validator import EditingPlanValidator
from app.domains.video.editing.strategies import get_editing_strategy, EditingStrategy
from app.domains.video.schemas import (
    KeyEvent,
    KeyEventEvidence,
    VideoIntelligenceResponse,
)


def create_video_context() -> UnifiedVideoContext:
    return UnifiedVideoContext(
        video_id="test-video",
        duration_seconds=30.0,
        timeline=[
            VideoContextSegment(
                segment_id="scene-0",
                start_seconds=0.0,
                scene_number=0,
                end_seconds=10.0,
                visual=VisualContext(
                    description="A person enters the room",
                    tags=["person", "room"],
                    objects=["person"],
                    actions=["entering"],
                ),
                transcript=[],
                semantic_tags=["person", "room"],
                evidence_refs=[
                    EvidenceReference(
                        source="scenes",
                        locator="scene:0",
                    )
                ],
            ),
            VideoContextSegment(
                segment_id="scene-1",
                start_seconds=10.0,
                scene_number=1,
                end_seconds=20.0,
                visual=VisualContext(
                    description="A person demonstrates a product",
                    tags=["product", "demonstration"],
                    objects=["product"],
                    actions=["demonstrating"],
                ),
                transcript=[],
                semantic_tags=["product", "demonstration"],
                evidence_refs=[
                    EvidenceReference(
                        source="scenes",
                        locator="scene:1",
                    )
                ],
            ),
            VideoContextSegment(
                segment_id="scene-2",
                start_seconds=20.0,
                scene_number=2,
                end_seconds=30.0,
                visual=VisualContext(
                    description="The person concludes the demonstration",
                    tags=["person", "conclusion"],
                    objects=["person"],
                    actions=["concluding"],
                ),
                transcript=[],
                semantic_tags=["person", "conclusion"],
                evidence_refs=[
                    EvidenceReference(
                        source="scenes",
                        locator="scene:2",
                    )
                ],
            ),
        ],
    )


def create_intelligence() -> VideoIntelligenceResponse:
    return VideoIntelligenceResponse(
        video_id="test-video",
        summary="A person demonstrates a product.",
        main_topic="Product demonstration",
        temporal_events=[
            KeyEvent(
                title="Introduction",
                description="The person enters the room",
                start_seconds=1.0,
                end_seconds=5.0,
                event_type="visual",
                importance=2,
                evidence_refs=[
                    KeyEventEvidence(
                        source="scenes",
                        locator="scene:0",
                    )
                ],
            ),
            KeyEvent(
                title="Main Demonstration",
                description="The person demonstrates the product",
                start_seconds=11.0,
                end_seconds=18.0,
                event_type="multimodal",
                importance=5,
                evidence_refs=[
                    KeyEventEvidence(
                        source="scenes",
                        locator="scene:1",
                    )
                ],
            ),
            KeyEvent(
                title="Conclusion",
                description="The demonstration concludes",
                start_seconds=22.0,
                end_seconds=27.0,
                event_type="visual",
                importance=3,
                evidence_refs=[
                    KeyEventEvidence(
                        source="scenes",
                        locator="scene:2",
                    )
                ],
            ),
        ]
    )


def test_shorts_plan_is_generated_and_validated():
    context = create_video_context()
    intelligence = create_intelligence()

    original_event_titles = [
        event.title for event in intelligence.temporal_events
    ]

    planner = EditingPlanner()
    validator = EditingPlanValidator()

    plan = planner.plan(
        video_context=context,
        intelligence=intelligence,
        editing_format="shorts",
    )

    validator.validate(plan, context)

    assert plan.video_id == context.video_id
    assert plan.editing_format == "shorts"
    assert len(plan.segments) > 0
    assert plan.target_duration_seconds > 0

    assert plan.segments[0].title == "Main Demonstration"
    assert "opening hook" in plan.segments[0].selection_reason

    assert [
        event.title for event in intelligence.temporal_events
    ] == original_event_titles


def test_long_form_plan_preserves_chronological_order():
    context = create_video_context()
    intelligence = create_intelligence()

    planner = EditingPlanner()
    validator = EditingPlanValidator()

    plan = planner.plan(
        video_context=context,
        intelligence=intelligence,
        editing_format="long_form",
    )

    validator.validate(plan, context)

    source_starts = [
        segment.source_start_seconds
        for segment in plan.segments
    ]

    assert source_starts == sorted(source_starts)
    assert plan.segments[0].title == "Introduction"


def test_hook_selection_prefers_earlier_event_when_importance_is_equal():
    intelligence = create_intelligence()

    intelligence.temporal_events = [
        KeyEvent(
            title="Later Event",
            description="An important later event",
            start_seconds=15.0,
            end_seconds=18.0,
            event_type="visual",
            importance=5,
            evidence_refs=[
                KeyEventEvidence(
                    source="scenes",
                    locator="scene:1",
                )
            ],
        ),
        KeyEvent(
            title="Earlier Event",
            description="An important earlier event",
            start_seconds=5.0,
            end_seconds=8.0,
            event_type="visual",
            importance=5,
            evidence_refs=[
                KeyEventEvidence(
                    source="scenes",
                    locator="scene:0",
                )
            ],
        ),
    ]

    planner = EditingPlanner()
    strategy = get_editing_strategy("shorts")

    selected_events = planner._select_events(
        intelligence=intelligence,
        strategy=strategy,
    )

    assert selected_events[0].title == "Earlier Event"
    assert hook_event.title == "Earlier Event"


def test_hook_selection_prefers_earlier_event_when_importance_is_equal():
    intelligence = create_intelligence()

    intelligence.temporal_events = [
        KeyEvent(
            title="Later Event",
            description="An important later event",
            start_seconds=15.0,
            end_seconds=18.0,
            event_type="visual",
            importance=5,
            evidence_refs=[
                KeyEventEvidence(
                    source="scenes",
                    locator="scene:1",
                )
            ],
        ),
        KeyEvent(
            title="Earlier Event",
            description="An important earlier event",
            start_seconds=5.0,
            end_seconds=8.0,
            event_type="visual",
            importance=5,
            evidence_refs=[
                KeyEventEvidence(
                    source="scenes",
                    locator="scene:0",
                )
            ],
        ),
    ]

    planner = EditingPlanner()
    strategy = get_editing_strategy("shorts")

    selected_events, hook_event = planner._select_events(
        intelligence=intelligence,
        strategy=strategy,
    )

    assert selected_events[0].title == "Earlier Event"
    assert hook_event.title == "Earlier Event"

def test_select_events_removes_overlapping_duplicates():
    planner = EditingPlanner()

    intelligence = create_intelligence()
    events = intelligence.temporal_events

    # 첫 번째 이벤트와 대부분 겹치는 중복 이벤트 추가
    duplicate = events[0].model_copy(
        update={
            "title": "Duplicate Introduction",
            "start_seconds": 1.5,
            "end_seconds": 4.5,
            "importance": 1,
        }
    )
    intelligence.temporal_events = [*events, duplicate]

    strategy = get_editing_strategy("shorts")
    selected_events, _ = planner._select_events(
        intelligence,
        strategy,
    )


    assert all(
        event.title != "Duplicate Introduction"
        for event in selected_events
    )


def test_select_events_respects_maximum_duration():
    planner = EditingPlanner()

    intelligence = create_intelligence()
    strategy = replace(
        get_editing_strategy("shorts"),
        target_duration_max=10,
    )

    selected_events, _ = planner._select_events(
        intelligence,
        strategy,
    )

    total_duration = sum(
        event.end_seconds - event.start_seconds
        for event in selected_events
    )

    assert total_duration <= strategy.target_duration_max


def test_select_events_does_not_mutate_original_order():
    planner = EditingPlanner()

    intelligence = create_intelligence()
    original_titles = [
        event.title for event in intelligence.temporal_events
    ]

    planner._select_events(
        intelligence,
        get_editing_strategy("shorts"),
    )

    assert [
        event.title for event in intelligence.temporal_events
    ] == original_titles


def test_build_segments_splits_event_across_multiple_scenes():
    planner = EditingPlanner()

    video_context = create_video_context()
    intelligence = create_intelligence()
    strategy = get_editing_strategy("shorts")

    event = intelligence.temporal_events[0].model_copy(
        update={
            "start_seconds": 8,
            "end_seconds": 15,
        }
    )

    segments = planner._build_segments(
        video_context,
        [event],
        strategy,
    )

    assert len(segments) == 2

    assert segments[0].source_start_seconds == 8
    assert segments[0].source_end_seconds == 10

    assert segments[1].source_start_seconds == 10
    assert segments[1].source_end_seconds == 15


def test_build_segments_never_exceeds_scene_boundaries():
    planner = EditingPlanner()

    video_context = create_video_context()
    intelligence = create_intelligence()
    strategy = get_editing_strategy("shorts")

    segments = planner._build_segments(
        video_context,
        intelligence.temporal_events,
        strategy,
    )

    for segment in segments:
        assert any(
            segment.source_start_seconds >= scene.start_seconds
            and segment.source_end_seconds <= scene.end_seconds
            for scene in video_context.timeline
        )


def test_build_segments_assigns_unique_ids_and_sequence_orders():
    planner = EditingPlanner()

    video_context = create_video_context()
    intelligence = create_intelligence()
    strategy = get_editing_strategy("shorts")

    segments = planner._build_segments(
        video_context,
        intelligence.temporal_events,
        strategy,
    )

    assert len({
        segment.segment_id for segment in segments
    }) == len(segments)

    assert [
        segment.sequence_order for segment in segments
    ] == list(range(len(segments)))


@pytest.mark.parametrize(
    "density",
    ["low", "medium", "high"],
)
def test_build_instructions_always_includes_caption(density):
    planner = EditingPlanner()

    event = KeyEvent(
        title="Test Event",
        description="Test description",
        start_seconds=0.0,
        end_seconds=5.0,
        event_type="visual",
        importance=4,
        evidence_refs=[],
    )

    strategy = EditingStrategy(
        editing_format="shorts",
        target_duration_min=15,
        target_duration_max=60,
        prioritize_hook=True,
        preserve_narrative=False,
        prioritize_highlights=True,
        allow_reordering=True,
        remove_silence=True,
        max_segment_duration=8,
        caption_density=density,
    )

    instructions = planner._build_instructions(
        event=event,
        start=0.0,
        end=5.0,
        strategy=strategy,
    )

    caption_instruction = next(
        instruction
        for instruction in instructions
        if instruction.instruction_type == "caption"
    )

    assert caption_instruction.parameters["density"] == density
