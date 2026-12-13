import asyncio
import time
import json

from langchain_ollama import ChatOllama
from app.core.schemas import SupervisorDecision


async def main():
    llm = ChatOllama(
        model="qwen2.5:7b",
        temperature=0,
    ).with_structured_output(SupervisorDecision)

    schema = SupervisorDecision.model_json_schema()
    print(json.dumps(schema, indent=2, ensure_ascii=False))
    print(f"\nSchema size: {len(json.dumps(schema))} characters")

    start = time.perf_counter()

    result = await llm.ainvoke(
    """
    The user says hello.

    Return this exact decision:
    - intent: generate_content
    - requirements: empty object
    - execution_plan: one step
      - agent: content
      - action: generate_greeting
      - depends_on: empty list
    - requires_approval: false
    - clarification_needed: false
    - clarification_question: null
    """
    )

    elapsed = time.perf_counter() - start

    print(result)
    print(f"Elapsed: {elapsed:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
