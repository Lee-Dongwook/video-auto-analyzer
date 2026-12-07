
from app.core.state import GraphState


def chat_input_node(state: GraphState) -> dict[str, str]:
    messages = state.get("messages", [])
    
    if not messages:
        # API/script callers pass user_request directly instead of chat messages.
        if state.get("user_request"):
            return {}
        raise ValueError("Chat Input requires at least one user message.")

    last_message = messages[-1]

    if isinstance(last_message, dict):
        role = last_message.get("role") or last_message.get("type")
        content = last_message.get("content")

        if role not in {"user", "human"}:
            raise ValueError("The latest message is not a user message.")
    
    else:
        role = getattr(last_message, "type", None)
        content = getattr(last_message, "content", None)

        if role not in {"human", "user"}:
            raise ValueError("The latest message is not a user message.")
    
    if isinstance(content, list):
        content = " ".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        )

    if not isinstance(content, str) or not content.strip():
        raise ValueError("User message cannot be empty.")

    return {
        "user_request": content.strip(),
    }
