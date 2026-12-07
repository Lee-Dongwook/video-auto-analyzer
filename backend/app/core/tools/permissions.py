
from app.core.state import AgentName


AGENT_TOOL_PERMISSIONS: dict[AgentName, list[str]] = {
    AgentName.VIDEO_ANALYSIS: [
        "get_video_metadata",
        "get_video_scenes",
        "get_video_transcript",
        "get_video_analysis",
        "get_video_visual_analysis",
        "get_video_audio_analysis",
    ],
    AgentName.VIDEO_EDITING: [
        "get_video_metadata",
        "get_video_scenes",
        "get_video_analysis",
        "create_timeline",
        "update_timeline",
        "render_video",
    ],
}
