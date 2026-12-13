import asyncio
import time

from app.core.decision.ollama import OllamaDecisionProvider


async def main():
    provider = OllamaDecisionProvider()

    start = time.perf_counter()

    result = await provider.analyze(
        user_request="Hello",
        source_video_ids=[],
        project_id=None,
        analysis_results={},
    )

    elapsed = time.perf_counter() - start

    print("\nResult:")
    print(result)

    print(f"\nTotal elapsed: {elapsed:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
