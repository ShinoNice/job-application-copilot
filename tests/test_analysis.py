"""Tests for the job analysis graph and endpoint. No real LLM is called."""

import pytest
from fastapi.testclient import TestClient

from copilot.analysis.graph import build_analysis_graph
from copilot.analysis.schemas import JobRequirements, MatchResult
from copilot.main import app, get_analysis_graph, jobs, load_profile

REQUIREMENTS = JobRequirements(
    must_have_skills=["Python", "LangGraph"],
    nice_to_have_skills=["Azure"],
    seniority="mid",
    min_years_experience=2,
    languages=["English"],
    work_mode="hybrid",
    visa_sponsorship="unknown",
)
MATCH = MatchResult(
    score=80,
    strengths=["Python", "LangGraph"],
    gaps=["No German"],
    summary="Strong fit on core skills.",
)


class FakeStructuredLLM:
    """Stands in for a chat model: returns canned objects per output schema."""

    def __init__(self):
        self.calls: list[tuple[type, list]] = []

    def with_structured_output(self, schema):
        llm = self

        class Runner:
            def invoke(self, messages):
                llm.calls.append((schema, messages))
                return {JobRequirements: REQUIREMENTS, MatchResult: MATCH}[schema]

        return Runner()


def test_graph_runs_extract_then_match():
    fake = FakeStructuredLLM()
    graph = build_analysis_graph(fake)

    result = graph.invoke({"job_text": "AI Engineer, Python", "profile": "I know Python"})

    assert result["requirements"] == REQUIREMENTS
    assert result["match"] == MATCH
    assert [schema for schema, _ in fake.calls] == [JobRequirements, MatchResult]
    # The matcher must see both the extracted requirements and the profile.
    match_prompt = fake.calls[1][1][-1][1]
    assert "LangGraph" in match_prompt and "I know Python" in match_prompt


@pytest.fixture
def client():
    jobs.clear()
    app.dependency_overrides[get_analysis_graph] = lambda: build_analysis_graph(
        FakeStructuredLLM()
    )
    app.dependency_overrides[load_profile] = lambda: "Test profile"
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_analyze_endpoint_returns_requirements_and_match(client):
    job = client.post(
        "/jobs",
        json={
            "title": "AI Engineer",
            "company": "Acme",
            "location": "Amsterdam",
            "description": "Python and LangGraph.",
        },
    ).json()

    response = client.post(f"/jobs/{job['id']}/analyze")

    assert response.status_code == 200
    body = response.json()
    assert body["match"]["score"] == 80
    assert body["requirements"]["must_have_skills"] == ["Python", "LangGraph"]


def test_analyze_unknown_job_returns_404(client):
    response = client.post("/jobs/999/analyze")
    assert response.status_code == 404
