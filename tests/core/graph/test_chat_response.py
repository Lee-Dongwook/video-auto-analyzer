import asyncio

from app.core.graph.nodes.chat_response import (
    APPROVAL_MESSAGE,
    create_chat_response_node,
)


class CountingProvider:
    def __init__(self):
        self.calls = []

    async def generate_response(self, **kwargs):
        self.calls.append(kwargs)
        return "llm"


def run(state):
    provider = CountingProvider()
    out = asyncio.run(create_chat_response_node(provider)(state))
    return out["messages"][0].content, provider.calls


def test_clarification_skips_llm():
    text, calls = run({"task_status": "waiting_for_input", "clarification_question": "어떤 영상인가요?"})
    assert text == "어떤 영상인가요?" and calls == []


def test_approval_skips_llm():
    text, calls = run({"task_status": "waiting_for_approval"})
    assert text == APPROVAL_MESSAGE and calls == []


def test_completed_calls_llm_without_empty_fields():
    text, calls = run({"task_status": "completed", "user_request": "hi", "errors": []})
    assert text == "llm"
    assert calls[0]["execution_result"] == {"task_status": "completed"}
