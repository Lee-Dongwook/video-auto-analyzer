import asyncio
import time

from langchain_ollama import ChatOllama
from app.core.schemas import SupervisorDecision


async def measure(llm, method: str):
    structured_llm = llm.with_structured_output(
        SupervisorDecision,
        method=method,
    )

    start = time.perf_counter()

    result = await structured_llm.ainvoke(
        """
        The user says hello.

        Return:
        - intent: generate_content
        - requirements: {}
        - execution_plan:
          - agent: content
          - action: generate_greeting
          - depends_on: []
        - requires_approval: false
        - clarification_needed: false
        - clarification_question: null
        """
    )

    elapsed = time.perf_counter() - start

    print(f"\n[{method}] {elapsed:.2f}s")
    print(result)


async def main():
    llm = ChatOllama(
        model="qwen2.5:7b",
        temperature=0,
    )

    await measure(llm, "json_schema")
    await measure(llm, "json_mode")
    await measure(llm, "function_calling")


if __name__ == "__main__":
    asyncio.run(main())
