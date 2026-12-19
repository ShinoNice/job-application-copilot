# Job Application Copilot

An agentic assistant that helps me run my own job search: it finds and ranks roles, tailors a CV and cover letter to a job description, and tracks applications. I'm building it to use it myself, and to show how I design, test and ship an LLM system end to end.

> Status: early. Day 1 is the skeleton (FastAPI + tests). See the roadmap below.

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

I write the core myself: the agent graph, the tools, the MCP server, retrieval and the eval harness. AI assistance is used for scaffolding (CI, Dockerfile, Terraform, UI), and every line is reviewed. My rule: nothing gets committed that I can't explain.

## Run locally

```bash
uv sync
uv run pytest
uv run uvicorn copilot.main:app --reload   # then open http://localhost:8000/health
```
