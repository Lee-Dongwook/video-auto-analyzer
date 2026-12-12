from typing import Any

from app.core.state import GraphState
from app.domains.chat.providers.base import ChatProvider
from app.domains.chat.providers.ollama import OllamaChatProvider
from langchain_core.messages import AIMessage

APPROVAL_MESSAGE = "요청하신 작업은 실행 전에 승인이 필요합니다. 진행할까요?"


def create_chat_response_node(
    chat_provider: ChatProvider | None = None,
):
    provider = chat_provider or OllamaChatProvider()

    async def chat_response_node(
        state: GraphState,
    ) -> dict[str, Any]:
        user_message = state.get("user_request", "")

        # No agent ran yet: answer is fixed, so skip the ~1 min LLM call.
        status = state.get("task_status")
        if status == "waiting_for_input" and state.get("clarification_question"):
            return {"messages": [AIMessage(content=state["clarification_question"])]}
        if status == "waiting_for_approval":
            return {"messages": [AIMessage(content=APPROVAL_MESSAGE)]}

        execution_result = {
            "task_status": state.get("task_status"),
            "execution_plan": state.get("execution_plan", []),
            "agent_results": state.get("agent_results", []),
            "errors": state.get("errors", []),
            "editing_plan": state.get("editing_plan"),
            "timeline_id": state.get("timeline_id"),
            "generated_content": state.get("generated_content"),
        }
        # Empty fields only cost prompt tokens.
        execution_result = {k: v for k, v in execution_result.items() if v}

        response = await provider.generate_response(
            user_message=user_message,
            execution_result=execution_result,
        )

        if not response:
            raise ValueError(
                "Chat Provider returned an empty response."
            )

        return {
            "messages": [
                AIMessage(content=response)
            ],
        }

    return chat_response_node
