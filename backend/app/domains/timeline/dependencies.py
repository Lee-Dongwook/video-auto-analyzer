from app.domains.timeline.service import TimelineService

timeline_service = TimelineService()


def get_timeline_service() -> TimelineService:
    return timeline_service
