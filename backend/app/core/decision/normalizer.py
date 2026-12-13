from app.core.schemas import SupervisorDecision

def normalize_execution_plan(
    decision: SupervisorDecision,
    source_video_ids: list[str],
    analysis_results: dict | None = None,
) -> SupervisorDecision:
    normalized = decision.model_copy(deep=True)
    analysis_results = analysis_results or {}

    if not source_video_ids:
        return normalized
    
    has_all_analysis = all(
        isinstance(analysis_results.get(video_id), dict)
        and bool(analysis_results[video_id])
        for video_id in source_video_ids
    )

    if not has_all_analysis:
        return normalized
    
    has_video_analysis = any(
        step.agent == "video_analysis"
        for step in normalized.execution_plan
    )

    if has_video_analysis:
        return normalized
    
    for step in normalized.execution_plan:
        if step.agent in ("video_editing", "content"):
            step.depends_on = [
                dependency
                for dependency in step.depends_on
                if dependency != "video_analysis"
            ]

    return normalized

