
import pytest

from app.core.schemas import ExecutionStepSchema, SupervisorDecision
from app.core.decision.normalizer import normalize_execution_plan


def create_decision(
    agents: list[str],
    dependencies: dict[str, list[str]] | None = None,
) -> SupervisorDecision:
    dependencies = dependencies or {}

    return SupervisorDecision(
        intent="create_edit",
        execution_plan=[
            ExecutionStepSchema(
                agent=agent,
                action=f"{agent}_action",
                depends_on=dependencies.get(agent, []),
            )
            for agent in agents
        ],
    )


def test_removes_dependency_when_all_analysis_exists():
    decision = create_decision(
        ["video_editing"],
        {"video_editing": ["video_analysis"]},
    )

    result = normalize_execution_plan(
        decision,
        ["video-001"],
        {"video-001": {"summary": "test", "scenes": []}},
    )

    assert result.execution_plan[0].depends_on == []


def test_keeps_dependency_when_one_video_analysis_is_missing():
    decision = create_decision(
        ["content"],
        {"content": ["video_analysis"]},
    )

    result = normalize_execution_plan(
        decision,
        ["video-001", "video-002"],
        {"video-001": {"summary": "test"}},
    )

    assert result.execution_plan[0].depends_on == ["video_analysis"]


def test_keeps_plan_when_analysis_results_are_empty():
    decision = create_decision(
        ["video_editing"],
        {"video_editing": ["video_analysis"]},
    )

    result = normalize_execution_plan(
        decision,
        ["video-001"],
        {},
    )

    assert result.execution_plan[0].depends_on == ["video_analysis"]


def test_keeps_dependency_when_video_analysis_is_in_plan():
    decision = create_decision(
        ["video_analysis", "video_editing"],
        {"video_editing": ["video_analysis"]},
    )

    result = normalize_execution_plan(
        decision,
        ["video-001"],
        {"video-001": {"summary": "test"}},
    )

    assert result.execution_plan[1].depends_on == ["video_analysis"]


def test_does_not_mutate_original_decision():
    decision = create_decision(
        ["video_editing"],
        {"video_editing": ["video_analysis"]},
    )

    normalize_execution_plan(
        decision,
        ["video-001"],
        {"video-001": {"summary": "test"}},
    )

    assert decision.execution_plan[0].depends_on == ["video_analysis"]
