
from app.core.schemas import SupervisorDecision


class ExecutionPlanValidationError(ValueError):
    """Raised when a supervisor execution plan is invalid."""


def validate_execution_plan(
    decision: SupervisorDecision,
) -> SupervisorDecision:
    plan = decision.execution_plan

    if decision.intent == "unknown" and plan:
        raise ExecutionPlanValidationError(
            "Unknown intent cannot have an execution plan."
        )

    agents = [step.agent for step in plan]

    if len(agents) != len(set(agents)):
        raise ExecutionPlanValidationError(
            "Execution plan contains duplicate agents."
        )

    agent_positions = {
        agent: index
        for index, agent in enumerate(agents)
    }

    for index, step in enumerate(plan):
        if step.agent in step.depends_on:
            raise ExecutionPlanValidationError(
                f"Agent '{step.agent}' cannot depend on itself."
            )

        for dependency in step.depends_on:
            if dependency not in agent_positions:
                raise ExecutionPlanValidationError(
                    f"Dependency '{dependency}' is missing "
                    "from the execution plan."
                )

            if agent_positions[dependency] >= index:
                raise ExecutionPlanValidationError(
                    f"Dependency '{dependency}' must appear "
                    f"before agent '{step.agent}'."
                )

    if decision.clarification_needed and plan:
        raise ExecutionPlanValidationError(
            "Execution plan must be empty when clarification is needed."
        )

    if (
        decision.clarification_needed
        and not decision.clarification_question
    ):
        raise ExecutionPlanValidationError(
            "Clarification question is required."
        )

    return decision
