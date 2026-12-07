from app.core.state import AgentName

# Only list tools registered in create_agent_registry(); ToolContext rejects unknown names.
AGENT_TOOL_PERMISSIONS: dict[AgentName, list[str]] = {
    "video_analysis": [
        "get_video_metadata",
        "get_video_scenes",
        "get_video_visual_analysis",
        "get_video_audio_analysis",
    ],
    "video_editing": [
        "get_video_metadata",
        "get_video_scenes",
    ],
}
