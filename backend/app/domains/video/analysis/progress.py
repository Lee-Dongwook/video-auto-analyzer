from app.domains.jobs.dependencies import get_job_service


class AnalysisProgressReporter:
    def __init__(self, job_id: str):
        self.job_id = job_id
        self.job_service = get_job_service()

    def report(
        self,
        stage: str,
        progress: int,
        message: str,
    ) -> None:
        self.job_service.update_stage(
            job_id=self.job_id,
            current_stage=stage,
            message=message,
            progress=progress,
        )
