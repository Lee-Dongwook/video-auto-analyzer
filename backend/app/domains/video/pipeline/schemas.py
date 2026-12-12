from app.domains.timeline.schemas import TimelineSchema
from app.domains.video.editing.schemas import EditingPlan
from pydantic import BaseModel


class VideoProductionResponse(BaseModel):
    editing_plan: EditingPlan
    timeline: TimelineSchema
