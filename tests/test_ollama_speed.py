import asyncio
import time

from langchain_ollama import ChatOllama


async def measure(label, call):
    start = time.perf_counter()
    result = await call()
    elapsed = time.perf_counter() - start

    print(f"\n[{label}] {elapsed:.2f}s")
    print(result)


async def main():
    llm = ChatOllama(
        model="qwen2.5:7b",
        temperature=0,
    )

    await measure(
        "Plain",
        lambda: llm.ainvoke("Say hello in one sentence."),
    )

    structured_llm = llm.with_structured_output(
        {
            "title": "Greeting",
            "description": "A short greeting",
            "type": "object",
            "properties": {
                "message": {"type": "string"}
            },
            "required": ["message"],
        }
    )

    await measure(
        "Structured",
        lambda: structured_llm.ainvoke(
            "Return a short greeting."
        ),
    )


if __name__ == "__main__":
    asyncio.run(main())
