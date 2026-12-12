from app.core.state import AgentName, ExecutionStep


class DependencyExecutionError(Exception):
    pass

def validate_execution_plan(
    execution_plan: list[ExecutionStep],
    available_agents: set[AgentName] | None = None,
) -> None:

    if available_agents is not None:
        for step in execution_plan:
            agent = step["agent"]

            if agent not in available_agents:
                raise DependencyExecutionError(
                    f"Agent '{agent}' is not registered."
                )

    agents = [step["agent"] for step in execution_plan]

    if len(agents) != len(set(agents)):
        raise ValueError(
            "An agent can only appear once in an execution plan."
        ) 

    agent_set = set(agents)

    for step in execution_plan:
        agent = step["agent"]
        dependencies = step.get("depends_on", [])

        if agent in dependencies:
            raise ValueError(
                f"Agent cannot depend on itself: {agent}"
            )
        
        for dependency in dependencies:
            if dependency not in agent_set:
                raise ValueError(
                    f"Unknown dependency: {dependency} for {agent}"
                )
    
    visited: set[AgentName] = set()
    visiting: set[AgentName] = set()

    dependency_map = {
        step["agent"]: step.get("depends_on", [])
        for step in execution_plan
    }

    def visit(agent: AgentName) -> None:
        if agent in visiting:
            raise ValueError(
                f"Circular dependency detected: {agent}"
            )
        
        if agent in visited:
            return

        visiting.add(agent)

        for dependency in dependency_map[agent]:
            visit(dependency)
        
        visiting.remove(agent)
        visited.add(agent)
    
    for agent in agents:
        visit(agent)

def resolve_next_agent(
    execution_plan: list[ExecutionStep],
) -> AgentName | None:
    status_map = {
        step["agent"]: step["status"]
        for step in execution_plan
    }

    for step in execution_plan:
        if step["status"] == "failed":
            raise DependencyExecutionError(
                f"Agent execution failed: {step['agent']}"
            )
    
    for step in execution_plan:
        if step["status"] != "pending":
            continue
        
        dependencies = step.get("depends_on", [])
        
        if any(
            status_map[dependency] == "failed"
            for dependency in dependencies
        ):
            raise DependencyExecutionError(
                f"Dependency failed for agent: {step['agent']}"
            )
        
        if all(
            status_map[dependency] == "completed"
            for dependency in dependencies
        ):
            return step["agent"]
    
    if all(
        step["status"] == "completed"
        for step in execution_plan
    ):
        return None

    if not execution_plan:
        return None
    
    raise DependencyExecutionError(
        "No executable agent found. "
        "The execution plan may contain unresolved dependencies."
    )
