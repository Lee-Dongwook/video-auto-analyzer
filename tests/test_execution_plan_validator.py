
import pytest

from app.core.schemas import (
    ExecutionStepSchema,
    SupervisorDecision,
)
from app.core.decision.validator import (
    ExecutionPlanValidationError,
    validate_execution_plan,
)


def make_decision(
    intent="create_edit",
    execution_plan=None,
    clarification_needed=False,
    clarification_question=None,
):
    return SupervisorDecision(
        intent=intent,
        execution_plan=execution_plan or [],
        clarification_needed=clarification_needed,
        clarification_question=clarification_question,
    )


def make_step(agent, action, depends_on=None):
    return ExecutionStepSchema(
        agent=agent,
        action=action,
        depends_on=depends_on or [],
    )


# 1. 정상적인 실행 계획
def test_valid_execution_plan():
    decision = make_decision(
        execution_plan=[
            make_step("video_analysis", "analyze_video"),
            make_step(
                "video_editing",
                "create_edit",
                ["video_analysis"],
            ),
        ]
    )

    result = validate_execution_plan(decision)

    assert result == decision


# 2. 중복 Agent 차단
def test_duplicate_agent_is_rejected():
    decision = make_decision(
        execution_plan=[
            make_step("video_analysis", "analyze_video"),
            make_step("video_analysis", "analyze_video"),
        ]
    )

    with pytest.raises(ExecutionPlanValidationError):
        validate_execution_plan(decision)


# 3. 자기 자신을 Dependency로 지정
def test_self_dependency_is_rejected():
    decision = make_decision(
        execution_plan=[
            make_step(
                "video_analysis",
                "analyze_video",
                ["video_analysis"],
            )
        ]
    )

    with pytest.raises(ExecutionPlanValidationError):
        validate_execution_plan(decision)


# 4. 존재하지 않는 Dependency
def test_missing_dependency_is_rejected():
    decision = make_decision(
        execution_plan=[
            make_step(
                "video_editing",
                "create_edit",
                ["video_analysis"],
            )
        ]
    )

    with pytest.raises(ExecutionPlanValidationError):
        validate_execution_plan(decision)


# 5. Dependency 순서 오류
def test_dependency_order_is_rejected():
    decision = make_decision(
        execution_plan=[
            make_step(
                "video_editing",
                "create_edit",
                ["video_analysis"],
            ),
            make_step("video_analysis", "analyze_video"),
        ]
    )

    with pytest.raises(ExecutionPlanValidationError):
        validate_execution_plan(decision)


# 6. Unknown intent에 실행 계획 존재
def test_unknown_intent_with_execution_plan_is_rejected():
    decision = make_decision(
        intent="unknown",
        execution_plan=[
            make_step("video_analysis", "analyze_video"),
        ],
    )

    with pytest.raises(ExecutionPlanValidationError):
        validate_execution_plan(decision)


# 7. Clarification과 실행 계획 동시 존재
def test_clarification_with_execution_plan_is_rejected():
    decision = make_decision(
        execution_plan=[
            make_step("video_analysis", "analyze_video"),
        ],
        clarification_needed=True,
        clarification_question="Which video should I analyze?",
    )

    with pytest.raises(ExecutionPlanValidationError):
        validate_execution_plan(decision)


# 8. Clarification 질문 누락
def test_clarification_without_question_is_rejected():
    decision = make_decision(
        clarification_needed=True,
    )

    with pytest.raises(ExecutionPlanValidationError):
        validate_execution_plan(decision)
