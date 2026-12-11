import pytest

from app.domains.jobs.repository import InMemoryJobRepository
from app.domains.jobs.schemas import JobStatus, JobType
from app.domains.jobs.service import (
    InvalidJobTransitionError,
    JobNotFoundError,
    JobService,
)


@pytest.fixture
def job_service():
    return JobService(InMemoryJobRepository())


@pytest.fixture
def created_job(job_service):
    return job_service.create_job(
        task_id="task-001",
        job_type=JobType.RENDERING,
    )


def test_create_job(job_service):
    job = job_service.create_job(
        task_id="task-001",
        job_type=JobType.RENDERING,
    )

    assert job.job_id
    assert job.task_id == "task-001"
    assert job.job_type == JobType.RENDERING
    assert job.status == JobStatus.QUEUED
    assert job.progress == 0


def test_get_job(job_service, created_job):
    job = job_service.get_job(created_job.job_id)

    assert job.job_id == created_job.job_id


def test_get_missing_job_raises_error(job_service):
    with pytest.raises(JobNotFoundError):
        job_service.get_job("missing-job")


def test_transition_queued_to_running(job_service, created_job):
    job = job_service.update_status(
        created_job.job_id,
        JobStatus.RUNNING,
    )

    assert job.status == JobStatus.RUNNING
    assert job.started_at is not None


def test_transition_running_to_succeeded(job_service, created_job):
    job_service.update_status(
        created_job.job_id,
        JobStatus.RUNNING,
    )

    job = job_service.update_status(
        created_job.job_id,
        JobStatus.SUCCEEDED,
        result={"output_path": "storage/rendered/video.mp4"},
    )

    assert job.status == JobStatus.SUCCEEDED
    assert job.progress == 100
    assert job.result == {
        "output_path": "storage/rendered/video.mp4"
    }
    assert job.finished_at is not None


def test_transition_running_to_failed(job_service, created_job):
    job_service.update_status(
        created_job.job_id,
        JobStatus.RUNNING,
    )

    job = job_service.update_status(
        created_job.job_id,
        JobStatus.FAILED,
        error="Rendering failed.",
    )

    assert job.status == JobStatus.FAILED
    assert job.error == "Rendering failed."
    assert job.finished_at is not None


def test_cannot_transition_completed_job(job_service, created_job):
    job_service.update_status(
        created_job.job_id,
        JobStatus.CANCELLED,
    )

    with pytest.raises(InvalidJobTransitionError):
        job_service.update_status(
            created_job.job_id,
            JobStatus.RUNNING,
        )


def test_cannot_skip_running_state(job_service, created_job):
    with pytest.raises(InvalidJobTransitionError):
        job_service.update_status(
            created_job.job_id,
            JobStatus.SUCCEEDED,
        )

def test_list_jobs(job_service):
    first = job_service.create_job(
        task_id="task-001",
        job_type=JobType.RENDERING,
    )
    second = job_service.create_job(
        task_id="task-002",
        job_type=JobType.ANALYSIS,
    )

    jobs = job_service.list_jobs()

    assert len(jobs) == 2
    assert {job.job_id for job in jobs} == {
        first.job_id,
        second.job_id,
    }

def test_rejects_concurrent_invalid_transition(
    job_service,
    created_job,
):
    job_service.update_status(
        created_job.job_id,
        JobStatus.RUNNING,
    )

    with pytest.raises(InvalidJobTransitionError):
        job_service.update_status(
            created_job.job_id,
            JobStatus.RUNNING,
        )

def test_update_progress(job_service, created_job):
    job_service.update_status(
        created_job.job_id,
        JobStatus.RUNNING,
    )

    job = job_service.update_progress(
        created_job.job_id,
        50,
    )

    assert job.progress == 50


def test_progress_cannot_decrease(job_service, created_job):
    job_service.update_status(
        created_job.job_id,
        JobStatus.RUNNING,
    )

    job_service.update_progress(
        created_job.job_id,
        70,
    )

    with pytest.raises(InvalidJobTransitionError):
        job_service.update_progress(
            created_job.job_id,
            40,
        )


def test_progress_requires_running_status(job_service, created_job):
    with pytest.raises(InvalidJobTransitionError):
        job_service.update_progress(
            created_job.job_id,
            30,
        )


@pytest.mark.parametrize("progress", [-1, 101])
def test_progress_rejects_out_of_range_values(
    job_service,
    created_job,
    progress,
):
    job_service.update_status(
        created_job.job_id,
        JobStatus.RUNNING,
    )

    with pytest.raises(ValueError):
        job_service.update_progress(
            created_job.job_id,
            progress,
        )


def test_success_sets_progress_to_100(job_service, created_job):
    job_service.update_status(
        created_job.job_id,
        JobStatus.RUNNING,
    )

    job_service.update_progress(
        created_job.job_id,
        40,
    )

    job = job_service.update_status(
        created_job.job_id,
        JobStatus.SUCCEEDED,
    )

    assert job.progress == 100
