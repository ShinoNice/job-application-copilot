# Job Application Copilot

An agentic assistant that helps me run my own job search: it finds and ranks roles, tailors a CV and cover letter to a job description, and tracks applications. I'm building it to use it myself, and to show how I design, test and ship an LLM system end to end.

> Status: early. Slice 1 (job analysis with an LLM) is in. See the roadmap below.

## What it will do

- **Match**: score a job description against my profile and explain why.
- **Tailor**: draft CV bullets and a cover letter grounded in my real experience (no invented facts).
- **Track**: keep the pipeline of applications, stages and follow-ups.
- **Research**: answer questions about a company or role from a curated knowledge base.

## Architecture (planned)

| Layer | Choice | Why |
|---|---|---|
| API | FastAPI | Typed, async, easy to test |
| Agent | LangGraph with tool calling | Explicit graph, state I can reason about |
| Tools | Exposed through my own MCP server | Same tools usable from any MCP client |
| Data | Postgres + pgvector | One database for records and embeddings |
| Observability | LangSmith | Traces for every agent run |
| Evals | Golden set, run in CI (GitHub Actions) | Regressions fail the build |
| Deploy | Docker, Terraform, Azure Container Apps | Reproducible infra |

## Roadmap

- [x] Skeleton: FastAPI app, `/health`, tests
- [x] Jobs API (in memory) + slice 1: analyse a job against my profile (LangGraph + Claude Haiku)
- [ ] Agent with 3 tools running locally (end of January)
- [ ] MCP server + eval suite in CI (mid February)
- [ ] Production hardening, public demo, video (end of February)

## Production concerns

The demo will be public, so it has to be safe to leave running. Planned before launch:

- **Rate limiting**: per user/IP and a global daily cap.
- **Spend caps**: a hard monthly limit at the LLM provider, plus an app-level budget check.
- **Token budgets**: max input/output tokens per request and per conversation; cheap model by default.
- **Guardrails**: input validation, prompt-injection checks on retrieved text, PII handling, refusal of off-topic use.
- **Abuse fallback**: demo mode with cached answers, or bring-your-own-key.

## How I use AI on this project

I build with an AI coding assistant, the way many teams now work, and I own the result. The project is built in vertical slices; after each slice I review the code, explain how it works without notes, and make changes by hand. One of the agent's tools is written entirely by me from scratch. My rule: nothing stays in `main` that I can't explain.

## Run locally

```bash
uv sync
uv run pytest                      # no API key needed, the LLM is faked
cp .env.example .env               # add your ANTHROPIC_API_KEY
cp data/profile.example.md data/profile.md   # describe yourself
uv run uvicorn copilot.main:app --reload --env-file .env
```

Then open http://localhost:8000/docs, create a job with `POST /jobs` and call `POST /jobs/{id}/analyze`.

## How job analysis works

```
job text ──► extract_requirements ──► score_match ──► JSON
              (structured output:      (requirements +
               JobRequirements)          profile ► MatchResult)
```

Two LLM calls, each forced into a Pydantic schema with structured output, so the API always returns valid, typed JSON. The graph takes the chat model as an argument, which keeps the provider swappable and lets tests run with a fake model.
