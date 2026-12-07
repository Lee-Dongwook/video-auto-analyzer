import pytest
from app.infrastructure.llm.factory import get_chat_model


@pytest.mark.integration
def test_ollama_connection():
    model = get_chat_model()

    response = model.invoke(
        "Explain what an AI video analysis system does in one sentence."
    )

    assert response.content
    print(response.content)
