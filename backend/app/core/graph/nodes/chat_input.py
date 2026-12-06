from langchain_core.messages import HumanMessage

from app.core.state import GraphState


def chat_input_node(state: GraphState) -> dict[str, str]:
    messages = state.get("messages", [])

    user_message = next(
        (
            message
            for message in reversed(messages)
            if isinstance(message, HumanMessage)
        ),
        None,
    )

    if user_message is None:
        existing_request = state.get("user_request")

        if existing_request:
            return {"user_request": existing_request}

        raise ValueError(
            "Chat Input requires at least one user message."
        )

    content = user_message.content

    if not isinstance(content, str) or not content.strip():
        raise ValueError("User message cannot be empty.")

    return {
        "user_request": content.strip(),
    }
