from typing import Any
from uuid import uuid4

from app.core.graph.runtime import GraphRuntime
from app.core.state import GraphState
from app.domains.chat.providers.base import ChatProvider
from app.domains.chat.providers.ollama import OllamaChatProvider
from app.domains.chat.schemas import (
    ChatMessageRequest,
    ChatMessageResponse,
)


class ChatService:
    def __init__(
        self,
        graph_runtime: GraphRuntime | None = None,
        chat_provider: ChatProvider | None = None,
    ) -> None:
        self.graph_runtime = graph_runtime or GraphRuntime()
        self.chat_provider = chat_provider or OllamaChatProvider()

    async def send_message(
        self,
        request: ChatMessageRequest,
    ) -> ChatMessageResponse:
        thread_id = request.thread_id or str(uuid4())

        initial_state: GraphState = {
            "thread_id": thread_id,
            "task_id": str(uuid4()),
            "user_request": request.message,
            "task_status": "pending",
            "execution_plan": [],
            "agent_results": [],
            "errors": [],
            "completed_agents": [],
            "failed_agents": [],
        }

        execution_result = await self.graph_runtime.execute(
            initial_state=initial_state,
            thread_id=thread_id,
        )

        response_message = await self.chat_provider.generate_response(
            user_message=request.message,
            execution_result=execution_result,
        )

        return ChatMessageResponse(
            thread_id=thread_id,
            message=response_message,
            task_status=execution_result.get(
                "task_status",
                "failed",
            ),
            agent_results=execution_result.get(
                "agent_results",
                [],
            ),
        )
