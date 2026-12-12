from pydantic import BaseModel

from app.domains.video.editing.schemas import EditingPlan
from app.domains.timeline.schemas import TimelineSchema


class VideoProductionResponse(BaseModel):
    editing_plan: EditingPlan
    timeline: TimelineSchema
