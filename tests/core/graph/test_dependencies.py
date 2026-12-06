
import pytest

from app.core.graph.dependencies import (
    DependencyExecutionError,
    resolve_next_agent,
    validate_execution_plan,
)


def create_step(agent, depends_on=None, status="pending"):
    return {
        "agent": agent,
        "action": "test",
        "status": status,
        "depends_on": depends_on or [],
        "input_refs": [],
        "output_refs": [],
    }


def test_validate_execution_plan():
    plan = [
        create_step("video_analysis"),
        create_step(
            "video_editing",
            ["video_analysis"],
        ),
    ]

    validate_execution_plan(plan)


def test_reject_circular_dependency():
    plan = [
        create_step("video_analysis", ["video_editing"]),
        create_step("video_editing", ["video_analysis"]),
    ]

    with pytest.raises(ValueError):
        validate_execution_plan(plan)


def test_reject_unknown_dependency():
    plan = [
        create_step(
            "video_editing",
            ["video_analysis"],
        ),
    ]

    with pytest.raises(ValueError):
        validate_execution_plan(plan)


def test_resolve_next_agent_with_dependencies():
    plan = [
        create_step("video_analysis", status="completed"),
        create_step(
            "video_editing",
            ["video_analysis"],
        ),
        create_step(
            "content",
            ["video_editing"],
        ),
    ]

    assert resolve_next_agent(plan) == "video_editing"


def test_wait_for_dependencies():
    plan = [
        create_step("video_analysis"),
        create_step(
            "video_editing",
            ["video_analysis"],
        ),
    ]

    assert resolve_next_agent(plan) == "video_analysis"


def test_reject_execution_after_dependency_failure():
    plan = [
        create_step("video_analysis", status="failed"),
        create_step(
            "video_editing",
            ["video_analysis"],
        ),
    ]

    with pytest.raises(DependencyExecutionError):
        resolve_next_agent(plan)


def test_all_completed_returns_none():
    plan = [
        create_step("video_analysis", status="completed"),
        create_step(
            "video_editing",
            ["video_analysis"],
            status="completed",
        ),
    ]

    assert resolve_next_agent(plan) is None
