import json
from typing import Any

from app.core.config import settings
from app.domains.chat.providers.base import ChatProvider
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

SYSTEM_PROMPT = """
당신은 AI Video Production Platform의 대화형 어시스턴트입니다.

사용자의 요청과 LangGraph 멀티 에이전트 실행 결과를 바탕으로
사용자가 이해하기 쉬운 한국어 응답을 작성하세요.

규칙:
1. 실제 실행 결과에 존재하는 정보만 전달하세요.
2. 완료되지 않은 작업을 완료되었다고 표현하지 마세요.
3. 실행 실패 시 원인을 명확하게 설명하세요.
4. Agent 실행 결과를 단순 나열하지 말고 사용자 관점에서 요약하세요.
5. 불필요한 기술적 설명은 피하세요.
6. 결과에 정보가 부족하다면 추측하지 마세요.
7. 3~5문장 이내로 간결하게 답하세요.
"""

HUMAN_PROMPT = """
사용자 요청:
{user_message}

LangGraph 실행 결과:
{execution_result}

위 정보를 바탕으로 사용자에게 전달할 응답을 작성하세요.
"""


class OllamaChatProvider(ChatProvider):
    def __init__(
        self,
        model: str = "qwen2.5:7b",
        temperature: float = 0.3,
    ) -> None:
        self.llm = ChatOllama(
            model=model,
            temperature=temperature,
            base_url=settings.ollama_base_url,
            # ponytail: hard cap on output; raise if answers get cut off.
            num_predict=400,
        )

        self.prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                ("human", HUMAN_PROMPT),
            ]
        )

        self.chain = self.prompt | self.llm

    async def generate_response(
        self,
        user_message: str,
        execution_result: dict[str, Any],
    ) -> str:
        response = await self.chain.ainvoke(
            {
                "user_message": user_message,
                "execution_result": json.dumps(
                    execution_result,
                    ensure_ascii=False,
                    default=str,
                ),
            }
        )

        content = response.content

        if not isinstance(content, str):
            raise TypeError(
                "Chat LLM returned an unexpected response format."
            )

        return content.strip()
