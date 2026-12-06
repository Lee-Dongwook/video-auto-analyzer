from typing import Any

from langchain_core.messages import AIMessage

from app.core.state import GraphState
from app.domains.chat.providers.base import ChatProvider
from app.domains.chat.providers.ollama import OllamaChatProvider


def create_chat_response_node(
    chat_provider: ChatProvider | None = None,
):
    provider = chat_provider or OllamaChatProvider()

    async def chat_response_node(
        state: GraphState,
    ) -> dict[str, Any]:
        user_message = state.get("user_request", "")

        execution_result = {
            "task_status": state.get("task_status"),
            "execution_plan": state.get("execution_plan", []),
            "agent_results": state.get("agent_results", []),
            "errors": state.get("errors", []),
            "editing_plan": state.get("editing_plan"),
            "timeline_id": state.get("timeline_id"),
            "generated_content": state.get("generated_content"),
        }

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
