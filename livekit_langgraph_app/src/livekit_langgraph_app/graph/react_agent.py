from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import create_react_agent

from livekit_langgraph_app.config import get_settings


@tool
def add(a: int, b: int) -> int:
    """Add two integers and return the sum."""
    return a + b


def build_graph() -> CompiledStateGraph:
    """Return a compiled LangGraph ReAct agent (same tool as the root demo)."""
    settings = get_settings()
    model = ChatOpenAI(
        model=settings.openai_chat_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )
    return create_react_agent(model, tools=[add])
