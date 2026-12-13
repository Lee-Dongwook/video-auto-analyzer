
import asyncio
import json
import time

from app.core.config import settings
from app.core.decision.ollama import SYSTEM_PROMPT
from app.core.schemas import SupervisorDecision
from app.core.decision.validator import (
    validate_execution_plan,
)
from app.core.decision.normalizer import normalize_execution_plan

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama


TEST_CASES = [
    {
        "name": "TC-01-basic-clarification",
        "user_request": "Hello",
        "source_video_ids": [],
        "analysis_results": {},
        "expected_intent": "unknown",
        "expected_clarification": True,
        "expected_agents": [],
    },
    {
        "name": "TC-02-video-analysis",
        "user_request": "이 영상을 분석해 줘.",
        "source_video_ids": ["video-001"],
        "analysis_results": {},
        "expected_intent": "analyze_video",
        "expected_clarification": False,
        "expected_agents": ["video_analysis"],
    },
    {
        "name": "TC-03-content-generation",
        "user_request": "이 영상의 제목과 설명을 만들어 줘.",
        "source_video_ids": ["video-001"],
        "analysis_results": {
            "video-001": {
                "summary": "A cooking video about making pasta."
            }
        },
        "expected_intent": "generate_content",
        "expected_clarification": False,
        "expected_agents": ["content"],
    },
    {
        "name": "TC-04-video-editing",
        "user_request": "이 영상을 편집해 줘.",
        "source_video_ids": ["video-001"],
        "analysis_results": {},
        "expected_intent": "create_edit",
        "expected_clarification": False,
        "expected_agents": [
            "video_analysis",
            "video_editing",
        ],
    },
    {
        "name": "TC-05-analysis-and-editing",
        "user_request": "영상을 분석한 다음 하이라이트 중심으로 편집해 줘.",
        "source_video_ids": ["video-001"],
        "analysis_results": {},
        "expected_intent": "create_edit",
        "expected_clarification": False,
        "expected_agents": [
            "video_analysis",
            "video_editing",
        ],
    },
    {
        "name": "TC-06-existing-analysis",
        "user_request": "분석 결과를 바탕으로 영상을 편집해 줘.",
        "source_video_ids": ["video-001"],
        "analysis_results": {
            "video-001": {
                "summary": "A travel vlog.",
                "scenes": [
                    {"start": 0, "end": 10},
                    {"start": 10, "end": 20},
                ],
            }
        },
        "expected_intent": "create_edit",
        "expected_clarification": False,
        "expected_agents": ["video_editing"],
    },
    {
    "name": "TC-07-edit-without-source",
    "user_request": "이 영상을 편집해 줘.",
    "source_video_ids": [],
    "analysis_results": {},
    "expected_intent": "create_edit",
    "expected_clarification": True,
    "expected_agents": [],
    },
    {
    "name": "TC-08-generic-content-generation",
    "user_request": "유튜브 쇼츠용 동기부여 영상 대본을 작성해 줘.",
    "source_video_ids": [],
    "analysis_results": {},
    "expected_intent": "generate_content",
    "expected_clarification": False,
    "expected_agents": ["content"],
    },
    {
    "name": "TC-09-multiple-video-analysis",
    "user_request": "두 영상의 내용을 각각 분석해 줘.",
    "source_video_ids": ["video-001", "video-002"],
    "analysis_results": {},
    "expected_intent": "analyze_video",
    "expected_clarification": False,
    "expected_agents": ["video_analysis"],
    },
    {
    "name": "TC-10-edit-and-generate-content",
    "user_request": "영상을 편집하고 유튜브 제목과 설명도 만들어 줘.",
    "source_video_ids": ["video-001"],
    "analysis_results": {},
    "expected_intent": "create_edit",
    "expected_clarification": False,
    "expected_agents": ["video_analysis", "video_editing", "content"],
    },
    {
    "name": "TC-11-explicit-publishing",
    "user_request": "이 영상의 유튜브 게시를 준비해 줘.",
    "source_video_ids": ["video-001"],
    "analysis_results": {},
    "expected_intent": "publish",
    "expected_clarification": False,
    "expected_agents": [
        "video_analysis",
        "content",
        "publishing",
    ],
    },
    {
    "name": "TC-12-no-publishing-request",
    "user_request": "이 영상의 제목과 설명을 만들어 줘.",
    "source_video_ids": ["video-001"],
    "analysis_results": {},
    "expected_intent": "generate_content",
    "expected_clarification": False,
    "expected_agents": ["video_analysis", "content"],
    },
]


PROMPT = ChatPromptTemplate.from_messages(
    [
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
    ]
)


async def evaluate_model(model_name: str):
    llm = ChatOllama(
        model=model_name,
        temperature=0,
        base_url=settings.ollama_base_url,
        num_predict=256,
    ).with_structured_output(
        SupervisorDecision,
        method="json_schema",
    )

    chain = PROMPT | llm

    results = []

    for case in TEST_CASES:
        inputs = {
            "user_request": case["user_request"],
            "source_video_ids": case["source_video_ids"],
            "project_id": "test-project",
            "analysis_results": case["analysis_results"],
        }

        start = time.perf_counter()

        try:
            decision = await chain.ainvoke(inputs)
            elapsed = time.perf_counter() - start

            raw_agents = [
                step.agent
                for step in decision.execution_plan
            ]

            print(
                f"[{case['name']}] Raw execution plan:"
            )

            for step in decision.execution_plan:
                print(step.model_dump())

            validation_error = None

            try:
                normalized_decision = normalize_execution_plan(
                    decision=decision,
                    source_video_ids=case["source_video_ids"],
                    analysis_results=case["analysis_results"],
                )
                validated_decision = validate_execution_plan(
                    normalized_decision
                )
            except ValueError as error:
                validation_error = str(error)
                validated_decision = None

            if validated_decision is not None:
                actual_agents = [
                    step.agent
                    for step in validated_decision.execution_plan
                ]

                passed = (
                    validated_decision.intent == case["expected_intent"]
                    and validated_decision.clarification_needed
                    == case["expected_clarification"]
                    and actual_agents == case["expected_agents"]
                )
            else:
                actual_agents = raw_agents
                passed = False

            result = {
                "case": case["name"],
                "passed": passed,
                "elapsed": round(elapsed, 2),
                "intent": decision.intent,
                "clarification": decision.clarification_needed,
                "raw_agents": raw_agents,
                "validated_agents": (
                    actual_agents
                    if validated_decision is not None
                    else None
                ),
                "validation_error": validation_error,
            }

        except Exception as error:
            result = {
                "case": case["name"],
                "passed": False,
                "error": str(error),
            }

        results.append(result)

        print(json.dumps(result, ensure_ascii=False))

    passed_count = sum(
        1 for result in results if result["passed"]
    )

    print(f"\n[{model_name}]")
    print(f"Passed: {passed_count}/{len(TEST_CASES)}")

    return results


async def main():
    for model_name in ["qwen2.5:7b"]:
        print(f"\n{'=' * 50}")
        print(f"Evaluating {model_name}")
        print(f"{'=' * 50}")

        await evaluate_model(model_name)


if __name__ == "__main__":
    asyncio.run(main())
