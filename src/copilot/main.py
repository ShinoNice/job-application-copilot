from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Job Application Copilot")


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
