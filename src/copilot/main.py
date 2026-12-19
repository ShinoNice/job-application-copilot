from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from copilot.analysis.graph import build_analysis_graph
from copilot.analysis.schemas import JobAnalysis
from copilot.config import settings
from copilot.llm import get_llm

app = FastAPI(title="Job Application Copilot")

EXAMPLE_PROFILE = Path("data/profile.example.md")


class JobPostingCreate(BaseModel):
    """What the client sends: no id, the server assigns it."""

    title: str
    company: str
    location: str
    description: str


class JobPosting(JobPostingCreate):
    """What the API returns: the same fields plus the server-assigned id."""

    id: int


# In-memory store for now; replaced by Postgres in January.
jobs: list[JobPosting] = []


def get_analysis_graph():
    """FastAPI dependency. Tests override it with a graph built on a fake LLM."""
    return build_analysis_graph(get_llm())


def load_profile() -> str:
    path = settings.profile_path if settings.profile_path.exists() else EXAMPLE_PROFILE
    return path.read_text(encoding="utf-8")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/jobs", status_code=201)
def create_job(payload: JobPostingCreate) -> JobPosting:
    job = JobPosting(id=len(jobs) + 1, **payload.model_dump())
    jobs.append(job)
    return job


@app.get("/jobs")
def list_jobs() -> list[JobPosting]:
    return jobs


@app.post("/jobs/{job_id}/analyze")
def analyze_job(
    job_id: int,
    graph: Annotated[object, Depends(get_analysis_graph)],
    profile: Annotated[str, Depends(load_profile)],
) -> JobAnalysis:
    job = next((j for j in jobs if j.id == job_id), None)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    job_text = f"{job.title} at {job.company} ({job.location})\n\n{job.description}"
    result = graph.invoke({"job_text": job_text, "profile": profile})
    return JobAnalysis(requirements=result["requirements"], match=result["match"])
