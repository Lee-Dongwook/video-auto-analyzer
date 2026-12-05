from app.core.graph.router import route_to_next_agent


def test_routes_to_first_pending_agent():
    state = {
        "execution_plan": [
            {
                "agent": "video_analysis",
                "action": "Analyze video",
                "status": "completed",
                "input_refs": [],
                "output_refs": [],
            },
            {
                "agent": "video_editing",
                "action": "Create timeline",
                "status": "pending",
                "input_refs": [],
                "output_refs": [],
            },
            {
                "agent": "content",
                "action": "Generate captions",
                "status": "pending",
                "input_refs": [],
                "output_refs": [],
            },
        ]
    }

    assert route_to_next_agent(state) == "video_editing"


def test_returns_none_when_all_agents_completed():
    state = {
        "execution_plan": [
            {
                "agent": "video_analysis",
                "action": "Analyze video",
                "status": "completed",
                "input_refs": [],
                "output_refs": [],
            }
        ]
    }

    assert route_to_next_agent(state) is None


def test_returns_none_when_execution_plan_is_empty():
    assert route_to_next_agent({}) is None
