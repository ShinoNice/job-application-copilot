import pytest
from fastapi.testclient import TestClient

from copilot.main import app, jobs

client = TestClient(app)

VALID_JOB = {
    "title": "AI Engineer",
    "company": "Acme",
    "location": "Amsterdam",
    "description": "Build LLM agents in Python.",
}


@pytest.fixture(autouse=True)
def clear_jobs():
    jobs.clear()


def test_create_then_list_job():
    response = client.post("/jobs", json=VALID_JOB)
    assert response.status_code == 201
    assert response.json() == {"id": 1, **VALID_JOB}

    response = client.get("/jobs")
    assert response.status_code == 200
    assert response.json() == [{"id": 1, **VALID_JOB}]


def test_create_job_without_title_returns_422():
    payload = {k: v for k, v in VALID_JOB.items() if k != "title"}
    response = client.post("/jobs", json=payload)
    assert response.status_code == 422
