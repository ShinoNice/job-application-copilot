# AGENTS.md

Context for AI coding assistants working on this repo.

## What this is
Job Application Copilot: an agentic assistant for a job search (match, tailor, track, research).
Portfolio project; the owner must be able to explain every line in interviews.

## Stack
Python 3.12+, uv, FastAPI, Pydantic, LangGraph, langchain-anthropic (Claude Haiku by default),
pytest, ruff. Planned: Postgres + pgvector, own MCP server, LangSmith, evals in CI,
Docker + Terraform + Azure Container Apps.

## Layout
- `src/copilot/main.py`: FastAPI app and routes.
- `src/copilot/config.py`: settings from env / `.env`.
- `src/copilot/llm.py`: the only place that builds the chat model.
- `src/copilot/analysis/`: job analysis graph (schemas, prompts, graph).
- `data/profile.example.md`: example candidate profile; real `data/profile.md` is git-ignored.
- `tests/`: pytest; tests never call a real LLM (fake model via dependency overrides).

## Working rules
- Build in vertical slices: each PR is one complete, working feature with tests.
- Keep the model swappable: never import a provider SDK outside `llm.py`.
- Commits are authored by the owner only. No AI co-author trailers.
- Run `uv run ruff check . && uv run pytest` before every commit.
