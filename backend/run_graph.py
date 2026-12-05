
import asyncio
from pprint import pprint
from uuid import uuid4

from app.core.graph.builder import build_graph


async def main():
    video_id = "YOUR_VIDEO_ID"

    graph = build_graph()

    initial_state = {
        "thread_id": str(uuid4()),
        "task_id": str(uuid4()),
        "user_request": (
            f"업로드한 영상 {video_id}를 전체 분석해 줘. "
            "영상의 장면, 시각 정보, 음성, 전체적인 콘텐츠 특성을 분석해 줘."
        ),
        "source_video_ids": [video_id],
        "task_status": "pending",
    }

    print("=== LangGraph Execution Started ===")

    result = await graph.ainvoke(initial_state)

    print("\n=== LangGraph Execution Result ===")
    pprint(result)

    print("\n=== Execution Summary ===")
    print(f"Intent: {result.get('intent')}")
    print(f"Task Status: {result.get('task_status')}")
    print(f"Current Agent: {result.get('current_agent')}")
    print(f"Agent Results: {result.get('agent_results')}")


if __name__ == "__main__":
    asyncio.run(main())
