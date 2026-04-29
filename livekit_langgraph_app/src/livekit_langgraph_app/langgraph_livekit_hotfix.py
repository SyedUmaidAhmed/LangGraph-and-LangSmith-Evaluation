"""Patch LiveKit's LangGraph adapter for current langchain_core message API.

``livekit.plugins.langchain.langgraph._to_chat_chunk`` assigns ``msg.text`` to
the chat delta, but ``BaseMessage.text`` is a **method** (call ``msg.text()``).
That produced a ValidationError on ``ChoiceDelta.content`` and broke voice
(no LLM output, so no TTS).

Remove this module when LiveKit agents ships a fixed ``_to_chat_chunk``.
"""

from __future__ import annotations

from typing import Any

from langchain_core.messages import BaseMessageChunk


def apply_langgraph_text_hotfix() -> None:
    import livekit.agents.llm as livekit_llm
    import livekit.agents.utils as livekit_utils
    import livekit.plugins.langchain.langgraph as lg

    def _to_chat_chunk(msg: str | Any) -> livekit_llm.ChatChunk | None:
        message_id = livekit_utils.shortuuid("LC_")
        content: str | None = None

        if isinstance(msg, str):
            content = msg
        elif isinstance(msg, BaseMessageChunk):
            content = msg.text()
            if getattr(msg, "id", None):
                message_id = msg.id  # type: ignore[assignment]
        elif isinstance(msg, dict):
            raw = msg.get("content")
            if isinstance(raw, str):
                content = raw
        elif hasattr(msg, "content"):
            raw = msg.content
            if isinstance(raw, str):
                content = raw

        if not content:
            return None

        return livekit_llm.ChatChunk(
            id=message_id,
            delta=livekit_llm.ChoiceDelta(
                role="assistant",
                content=content,
            ),
        )

    lg._to_chat_chunk = _to_chat_chunk  # type: ignore[assignment]
