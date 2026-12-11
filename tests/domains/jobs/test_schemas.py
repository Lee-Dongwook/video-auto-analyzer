import pytest
from pydantic import ValidationError

from app.domains.jobs.schemas import (
    JobRecord,
    JobStatus,
    JobType,
)


@pytest.fixture
def valid_job_data():
    return {
        "job_id": "job-001",
        "task_id": "task-001",
        "job_type": JobType.RENDERING,
    }


def test_job_record_default_values(valid_job_data):
    job = JobRecord(**valid_job_data)

    assert job.status == JobStatus.QUEUED
    assert job.progress == 0
    assert job.result is None
    assert job.error is None
    assert job.started_at is None
    assert job.finished_at is None
    assert job.created_at is not None


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.QUEUED,
        JobStatus.RUNNING,
        JobStatus.SUCCEEDED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    ],
)
def test_job_record_accepts_all_statuses(valid_job_data, status):
    job = JobRecord(**valid_job_data, status=status)

    assert job.status == status


@pytest.mark.parametrize("progress", [0, 25, 50, 75, 100])
def test_job_record_accepts_valid_progress(valid_job_data, progress):
    job = JobRecord(**valid_job_data, progress=progress)

    assert job.progress == progress


@pytest.mark.parametrize("progress", [-1, 101])
def test_job_record_rejects_invalid_progress(valid_job_data, progress):
    with pytest.raises(ValidationError):
        JobRecord(**valid_job_data, progress=progress)


def test_job_record_accepts_result(valid_job_data):
    result = {"output_path": "storage/rendered/video.mp4"}

    job = JobRecord(
        **valid_job_data,
        status=JobStatus.SUCCEEDED,
        progress=100,
        result=result,
    )

    assert job.result == result


def test_job_record_accepts_error(valid_job_data):
    job = JobRecord(
        **valid_job_data,
        status=JobStatus.FAILED,
        error="Rendering failed.",
    )

    assert job.error == "Rendering failed."


def test_job_types():
    assert JobType.ANALYSIS.value == "analysis"
    assert JobType.RENDERING.value == "rendering"
    assert JobType.PUBLISHING.value == "publishing"
