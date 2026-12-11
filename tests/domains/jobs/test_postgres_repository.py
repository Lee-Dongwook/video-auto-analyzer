import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.domains.jobs.models import JobModel
from app.domains.jobs.postgres_repository import (
    PostgresJobRepository,
)
from app.domains.jobs.schemas import JobRecord, JobType, JobStatus
from app.infrastructure.database.base import Base


@pytest.fixture
def repository():
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    yield PostgresJobRepository(session_factory)

    engine.dispose()


@pytest.fixture
def sample_job():
    return JobRecord(
        job_id="job-001",
        task_id="task-001",
        job_type=JobType.RENDERING,
    )


def test_save_and_get_job(repository, sample_job):
    repository.save(sample_job)

    job = repository.get("job-001")

    assert job is not None
    assert job.job_id == "job-001"
    assert job.task_id == "task-001"
    assert job.job_type == JobType.RENDERING


def test_get_missing_job(repository):
    assert repository.get("missing-job") is None


def test_save_updates_existing_job(repository, sample_job):
    repository.save(sample_job)

    sample_job.progress = 50
    repository.save(sample_job)

    job = repository.get("job-001")

    assert job is not None
    assert job.progress == 50


def test_list_jobs(repository):
    first = JobRecord(
        job_id="job-001",
        task_id="task-001",
        job_type=JobType.RENDERING,
    )

    second = JobRecord(
        job_id="job-002",
        task_id="task-002",
        job_type=JobType.ANALYSIS,
    )

    repository.save(first)
    repository.save(second)

    jobs = repository.list()

    assert len(jobs) == 2
    assert {job.job_id for job in jobs} == {
        "job-001",
        "job-002",
    }

def test_transition_updates_job(repository, sample_job):
    repository.save(sample_job)

    updated = repository.transition(
        job_id=sample_job.job_id,
        expected_statuses={JobStatus.QUEUED},
        updates={"status": JobStatus.RUNNING},
    )

    assert updated is not None
    assert updated.status == JobStatus.RUNNING


def test_transition_rejects_stale_status(repository, sample_job):
    repository.save(sample_job)

    repository.transition(
        job_id=sample_job.job_id,
        expected_statuses={JobStatus.QUEUED},
        updates={"status": JobStatus.RUNNING},
    )

    updated = repository.transition(
        job_id=sample_job.job_id,
        expected_statuses={JobStatus.QUEUED},
        updates={"status": JobStatus.CANCELLED},
    )

    assert updated is None

    saved_job = repository.get(sample_job.job_id)
    assert saved_job.status == JobStatus.RUNNING

def test_update_progress(repository, sample_job):
    repository.save(sample_job)

    repository.transition(
        job_id=sample_job.job_id,
        expected_statuses={JobStatus.QUEUED},
        updates={"status": JobStatus.RUNNING},
    )

    updated = repository.update_progress(
        sample_job.job_id,
        60,
    )

    assert updated is not None
    assert updated.progress == 60


def test_update_progress_rejects_decreasing_value(
    repository,
    sample_job,
):
    repository.save(sample_job)

    repository.transition(
        job_id=sample_job.job_id,
        expected_statuses={JobStatus.QUEUED},
        updates={"status": JobStatus.RUNNING},
    )

    repository.update_progress(sample_job.job_id, 70)

    updated = repository.update_progress(
        sample_job.job_id,
        40,
    )

    assert updated is None
    assert repository.get(sample_job.job_id).progress == 70
