from app.domains.jobs.repository import InMemoryJobRepository
from app.domains.jobs.schemas import JobRecord, JobType, JobStatus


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

def test_transition_updates_job_atomically():
    repository = InMemoryJobRepository()

    job = JobRecord(
        job_id="job-001",
        task_id="task-001",
        job_type=JobType.RENDERING,
    )
    repository.save(job)

    updated = repository.transition(
        job_id="job-001",
        expected_statuses={JobStatus.QUEUED},
        updates={"status": JobStatus.RUNNING},
    )

    assert updated is not None
    assert updated.status == JobStatus.RUNNING


def test_transition_rejects_stale_status():
    repository = InMemoryJobRepository()

    job = JobRecord(
        job_id="job-001",
        task_id="task-001",
        job_type=JobType.RENDERING,
    )
    repository.save(job)

    repository.transition(
        job_id="job-001",
        expected_statuses={JobStatus.QUEUED},
        updates={"status": JobStatus.RUNNING},
    )

    # 이미 RUNNING이므로 QUEUED를 전제로 한 변경은 거부
    updated = repository.transition(
        job_id="job-001",
        expected_statuses={JobStatus.QUEUED},
        updates={"status": JobStatus.CANCELLED},
    )

    assert updated is None
    assert repository.get("job-001").status == JobStatus.RUNNING
