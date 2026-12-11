from app.domains.jobs.repository import InMemoryJobRepository
from app.domains.jobs.schemas import JobRecord, JobType


def test_repository_saves_and_retrieves_job():
    repository = InMemoryJobRepository()

    job = JobRecord(
        job_id="job-001",
        task_id="task-001",
        job_type=JobType.RENDERING,
    )

    repository.save(job)

    saved_job = repository.get("job-001")

    assert saved_job is not None
    assert saved_job.job_id == "job-001"
    assert saved_job.task_id == "task-001"


def test_repository_returns_none_for_missing_job():
    repository = InMemoryJobRepository()

    assert repository.get("missing-job") is None


def test_repository_returns_independent_copy():
    repository = InMemoryJobRepository()

    job = JobRecord(
        job_id="job-001",
        task_id="task-001",
        job_type=JobType.RENDERING,
    )

    repository.save(job)

    retrieved_job = repository.get("job-001")
    retrieved_job.progress = 50

    saved_job = repository.get("job-001")

    assert saved_job.progress == 0
