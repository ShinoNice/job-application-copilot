"""Job analysis graph: extract requirements, then score them against the profile.

START -> extract_requirements -> score_match -> END
"""

from typing import TypedDict

from langchain_core.language_models import BaseChatModel
from langgraph.graph import END, START, StateGraph

from copilot.analysis.prompts import EXTRACT_SYSTEM, MATCH_SYSTEM
from copilot.analysis.schemas import JobRequirements, MatchResult


class AnalysisState(TypedDict, total=False):
    job_text: str
    profile: str
    requirements: JobRequirements
    match: MatchResult


def build_analysis_graph(llm: BaseChatModel):
    """Build the graph around any chat model, so tests can pass a fake one."""
    extractor = llm.with_structured_output(JobRequirements)
    matcher = llm.with_structured_output(MatchResult)

    def extract_requirements(state: AnalysisState) -> AnalysisState:
        requirements = extractor.invoke(
            [("system", EXTRACT_SYSTEM), ("human", state["job_text"])]
        )
        return {"requirements": requirements}

    def score_match(state: AnalysisState) -> AnalysisState:
        prompt = (
            f"Job requirements (JSON):\n{state['requirements'].model_dump_json(indent=2)}\n\n"
            f"Candidate profile:\n{state['profile']}"
        )
        match = matcher.invoke([("system", MATCH_SYSTEM), ("human", prompt)])
        return {"match": match}

    graph = StateGraph(AnalysisState)
    graph.add_node("extract_requirements", extract_requirements)
    graph.add_node("score_match", score_match)
    graph.add_edge(START, "extract_requirements")
    graph.add_edge("extract_requirements", "score_match")
    graph.add_edge("score_match", END)
    return graph.compile()
