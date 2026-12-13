from app.core.schemas import SupervisorDecision, ExecutionStepSchema

def normalize_execution_plan(
    decision: SupervisorDecision,
    source_video_ids: list[str],
    analysis_results: dict | None = None,
) -> SupervisorDecision:
    normalized = decision.model_copy(deep=True)
    analysis_results = analysis_results or {}
    
    if normalized.intent == "unknown":
        normalized.execution_plan = []

    if normalized.clarification_needed:
        normalized.execution_plan = []

        if normalized.intent == "create_edit" and not source_video_ids:
            normalized.clarification_question = (
                "편집할 원본 영상을 업로드하거나 선택해 주세요."
            )
        else:
            normalized.clarification_question = (
                "요청을 처리하기 위해 추가 정보가 필요합니다. "
                "원하시는 작업을 조금 더 구체적으로 알려주세요."
            )

        return normalized

    if not source_video_ids:
        return normalized
    
    has_all_analysis = all(
        isinstance(analysis_results.get(video_id), dict)
        and bool(analysis_results[video_id])
        for video_id in source_video_ids
    )

    has_video_analysis = any(
        step.agent == "video_analysis"
        for step in normalized.execution_plan
    )

    needs_video_analysis = normalized.intent in (
        "created_edit",
        "generate_content",
    )

    if needs_video_analysis and not has_all_analysis and not has_video_analysis:
        normalized.execution_plan.insert(
            0,
            ExecutionStepSchema(
                agent="video_analysis",
                action="analyze_videos",
                depends_on=[],
            ),
        )
        has_video_analysis = True
    
    if has_all_analysis and not has_video_analysis:
        for step in normalized.execution_plan:
            if step.agent in ("video_editing", "content"):
                step.depends_on = [
                    dependency
                    for dependency in step.depends_on
                    if dependency != "video_analysis"
                ]

    return normalized

