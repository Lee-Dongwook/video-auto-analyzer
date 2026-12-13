
import asyncio
import time

from app.core.config import settings
from app.core.decision.ollama import SYSTEM_PROMPT
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama


async def main():
    llm = ChatOllama(
        model="qwen2.5:3b",
        temperature=0,
        base_url=settings.ollama_base_url,
        num_predict=256,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        (
            "human",
            """
            User request:
            {user_request}

            Source video IDs:
            {source_video_ids}

            Project ID:
            {project_id}

            Existing analysis results:
            {analysis_results}
            """,
        ),
    ])

    inputs = {
        "user_request": "Hello",
        "source_video_ids": [],
        "project_id": "Not provided",
        "analysis_results": {},
    }

    chain = prompt | llm

    start = time.perf_counter()
    result = await chain.ainvoke(inputs)
    elapsed = time.perf_counter() - start

    print("Elapsed:", elapsed)
    print("Ollama metadata:", result.response_metadata)
    print("Output:", result.content)


if __name__ == "__main__":
    asyncio.run(main())
