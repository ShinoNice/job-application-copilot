from typing import Literal

from pydantic import BaseModel, Field


class JobRequirements(BaseModel):
    """Structured facts extracted from a job posting."""

    must_have_skills: list[str] = Field(description="Skills the posting says are required.")
    nice_to_have_skills: list[str] = Field(description="Skills listed as a plus or preferred.")
    seniority: Literal["intern", "junior", "mid", "senior", "lead", "unknown"]
    min_years_experience: int | None = Field(description="Minimum years asked, if stated.")
    languages: list[str] = Field(description="Spoken languages required, e.g. English, German.")
    work_mode: Literal["onsite", "hybrid", "remote", "unknown"]
    visa_sponsorship: Literal["yes", "no", "unknown"]


class MatchResult(BaseModel):
    """How well a candidate profile fits the extracted requirements."""

    score: int = Field(ge=0, le=100, description="Overall fit from 0 to 100.")
    strengths: list[str] = Field(description="Requirements the profile clearly meets.")
    gaps: list[str] = Field(description="Requirements the profile misses or only partly meets.")
    summary: str = Field(description="Two or three sentences explaining the score.")


class JobAnalysis(BaseModel):
    requirements: JobRequirements
    match: MatchResult
