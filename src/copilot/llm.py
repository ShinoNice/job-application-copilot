from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel

from copilot.config import settings


def get_llm() -> BaseChatModel:
    """The one place that knows which provider and model we use."""
    return ChatAnthropic(
        model=settings.llm_model,
        max_tokens=settings.llm_max_tokens,
        api_key=settings.anthropic_api_key or None,
        temperature=0,
    )
