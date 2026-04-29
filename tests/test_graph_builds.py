"""Smoke test: LangGraph compiles without calling the LLM."""

import os

# Minimal env so Settings() and build_graph() can import
os.environ.setdefault("OPENAI_API_KEY", "sk-test-not-real")
os.environ.setdefault("LIVEKIT_URL", "wss://example.invalid")
os.environ.setdefault("LIVEKIT_API_KEY", "test")
os.environ.setdefault("LIVEKIT_API_SECRET", "test")


def test_build_graph_compiles() -> None:
    from livekit_langgraph_app.config import get_settings

    get_settings.cache_clear()
    from livekit_langgraph_app.graph import build_graph

    graph = build_graph()
    assert graph is not None
