import asyncio
import time

from langchain_ollama import ChatOllama
from app.core.schemas import SupervisorDecision


async def main():
    llm = ChatOllama(
        model="qwen2.5:7b",
        temperature=0,
        format=SupervisorDecision.model_json_schema(),
    )

    start = time.perf_counter()

    result = await llm.ainvoke(
        """
        The user says hello.
        Return intent generate_content.
        Create one content agent step with action generate_greeting.
        No dependencies, no approval, no clarification.
        """
    )

    elapsed = time.perf_counter() - start

    print(f"Elapsed: {elapsed:.2f}s")
    print(result.content)
    print(result.response_metadata)


if __name__ == "__main__":
    asyncio.run(main())
