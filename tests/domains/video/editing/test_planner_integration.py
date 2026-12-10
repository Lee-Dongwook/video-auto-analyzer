from app.domains.video.context.schemas import (
    EvidenceReference,
    UnifiedVideoContext,
    VideoContextSegment,
    VisualContext,
)
from app.domains.video.editing.planner import EditingPlanner
from app.domains.video.editing.validator import EditingPlanValidator
from app.domains.video.editing.strategies import get_editing_strategy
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
