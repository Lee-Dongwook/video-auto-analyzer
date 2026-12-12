from sqlalchemy import select, update
from sqlalchemy.orm import sessionmaker

from app.domains.jobs.models import JobModel
from app.domains.jobs.schemas import JobRecord, JobStatus, JobType
from app.infrastructure.database.session import get_session_factory

class PostgresJobRepository:
    def __init__(
        self,
        session_factory: sessionmaker | None = None,
    ):
        self.session_factory = (
            session_factory or get_session_factory()
        )
    
    @staticmethod
    def _to_record(model: JobModel) -> JobRecord:
        return JobRecord(
            job_id=model.job_id,
            task_id=model.task_id,
            job_type=model.job_type,
            status=model.status,
            progress=model.progress,
            current_stage=model.current_stage,
            message=model.message,
            result=model.result,
            error=model.error,
            created_at=model.created_at,
            started_at=model.started_at,
            finished_at=model.finished_at,
        )
    
    def save(self, job:JobRecord) -> None:
        with self.session_factory() as session:
            with session.begin():
                model = session.get(JobModel, job.job_id)

                if model is None:
                    model = JobModel(job_id=job.job_id)
                    session.add(model)
                
                model.task_id = job.task_id
                model.job_type = job.job_type.value
                model.status = job.status.value
                model.progress = job.progress
                model.result = job.result
                model.error = job.error
                model.created_at = job.created_at
                model.started_at = job.started_at
                model.finished_at = job.finished_at
                model.current_stage = job.current_stage
                model.message = job.message
    
    def get(self, job_id: str) -> JobRecord | None:
        with self.session_factory() as session:
            model = session.get(JobModel, job_id)

            if model is None:
                return None
            
            return self._to_record(model)
    
    def list(self) -> list[JobRecord]:
        with self.session_factory() as session:
            statement = select(JobModel).order_by(
                JobModel.created_at.desc()
            )

            models = session.scalars(statement).all()

            return [
                self._to_record(model)
                for model in models
            ]
    
    def transition(
        self,
        job_id: str,
        expected_statuses: set[JobStatus],
        updates: dict,
    ) -> JobRecord | None:
        values = {
            key: value.value if isinstance(value, (JobStatus, JobType)) else value
            for key, value in updates.items()
        }

        with self.session_factory() as session:
            with session.begin():
                statement = (
                    update(JobModel)
                    .where(
                        JobModel.job_id == job_id,
                        JobModel.status.in_(
                            [status.value for status in expected_statuses]
                        ),
                    )
                    .values(**values)
                )

                result = session.execute(statement)

                if result.rowcount != 1:
                    return None
                
                model = session.scalar(
                    select(JobModel).where(
                        JobModel.job_id == job_id
                    )
                )

                if model is None:
                    return None
                
                return self._to_record(model)
    
    def update_progress(
        self,
        job_id: str,
        progress: int,
    ) -> JobRecord | None:
        with self.session_factory() as session:
            with session.begin():
                statement = (
                    update(JobModel)
                    .where(
                        JobModel.job_id == job_id,
                        JobModel.status == JobStatus.RUNNING.value,
                        JobModel.progress <= progress,
                    )
                    .values(progress=progress)
                )

                result = session.execute(statement)

                if result.rowcount != 1:
                    return None
                
                model = session.scalar(
                    select(JobModel).where(
                        JobModel.job_id == job_id
                    )
                )

                if model is None:
                    return None
                
                return self._to_record(model)
    
    def update_stage(
        self,
        job_id: str,
        current_stage: str,
        message: str,
        progress: int,
    ) -> JobRecord | None:
        with self.session_factory() as session:
            with session.begin():
                statement = (
                    update(JobModel)
                    .where(
                        JobModel.job_id == job_id,
                        JobModel.status == JobStatus.RUNNING.value,
                        JobModel.progress <= progress,
                    )
                    .values(
                        current_stage=current_stage,
                        message=message,
                        progress=progress,
                    )
                )

                result = session.execute(statement)

                if result.rowcount != 1:
                    return None
                
                model = session.scalar(
                    select(JobModel).where(
                        JobModel.job_id == job_id
                    )
                )

                if model is None:
                    return None
                
                return self._to_record(model)
