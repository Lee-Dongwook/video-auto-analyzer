import asyncio
import time
from typing import Literal

from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama

from app.core.schemas import SupervisorDecision


class MinimalDecision(BaseModel):
    intent: str
    requires_approval: bool = False
    clarification_needed: bool = False


class StepSchema(BaseModel):
    agent: str
    action: str
    depends_on: list[str] = Field(default_factory=list)


class NestedDecision(BaseModel):
    intent: str
    execution_plan: list[StepSchema] = Field(default_factory=list)
    requires_approval: bool = False
    clarification_needed: bool = False


async def measure(llm, schema, label):
    structured_llm = llm.with_structured_output(schema)

    start = time.perf_counter()

    result = await structured_llm.ainvoke(
        """
        The user says hello.
        Return intent generate_content.
        Create one execution step:
        agent content, action generate_greeting.
        No dependencies. No approval required.
        No clarification needed.
        """
    )

    elapsed = time.perf_counter() - start
    print(f"\n[{label}] {elapsed:.2f}s")
    print(result)


async def main():
    llm = ChatOllama(
        model="qwen2.5:7b",
        temperature=0,
    )

    await measure(llm, MinimalDecision, "Minimal")
    await measure(llm, NestedDecision, "Nested")
    await measure(llm, SupervisorDecision, "Full")


if __name__ == "__main__":
    asyncio.run(main())
