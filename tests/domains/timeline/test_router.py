import pytest
from app.domains.timeline.router import timeline_service
from app.main import app
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    timeline_service._timelines.clear()
    return TestClient(app)


def test_create_timeline(client):
    response = client.post(
        "/api/v1/timelines",
        json={
            "project_id": "11111111-1111-4111-8111-111111111111",
            "name": "Test Timeline",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Test Timeline"
    assert data["project_id"] == "11111111-1111-4111-8111-111111111111"
    assert data["tracks"] == []
    assert "id" in data
