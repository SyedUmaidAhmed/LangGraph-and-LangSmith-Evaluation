"""LiveKit Agents entrypoint: voice session + LangGraph via LangChain LLM adapter."""

from __future__ import annotations

import os
import sys

from pydantic import ValidationError

# Apply `.env` before any LiveKit import may read `os.environ`.
import livekit_langgraph_app.config  # noqa: F401  (side effect: load `.env` before LiveKit)

from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    JobProcess,
    cli,
)
from livekit.plugins import langchain, openai, silero

from livekit_langgraph_app.config import get_settings
from livekit_langgraph_app.langgraph_livekit_hotfix import apply_langgraph_text_hotfix

apply_langgraph_text_hotfix()
from livekit_langgraph_app.graph import build_graph

server = AgentServer()


def prewarm(proc: JobProcess) -> None:
    proc.userdata["vad"] = silero.VAD.load()


server.setup_fnc = prewarm


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    settings = get_settings()
    graph = build_graph()

    agent = Agent(
        instructions=(
            "You are a concise voice assistant. "
            "Keep replies short and natural for speech. "
            "When the user asks for arithmetic, use the add tool when appropriate."
        ),
        llm=langchain.LLMAdapter(graph=graph),
    )

    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        stt=openai.STT(
            model=settings.openai_stt_model,
            api_key=settings.openai_api_key,
        ),
        tts=openai.TTS(
            model=settings.openai_tts_model,
            voice=settings.openai_tts_voice,
            api_key=settings.openai_api_key,
        ),
    )

    await session.start(agent=agent, room=ctx.room)
    await session.generate_reply(
        instructions="Greet the user briefly and ask how you can help."
    )


def run_dev() -> None:
    """Console script entry: `livekit-langgraph-agent` or `python -m livekit_langgraph_app`."""
    try:
        settings = get_settings()
    except ValidationError as exc:
        print(
            "Configuration error: set variables from livekit_langgraph_app/.env.example.\n"
            f"{exc}",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc
    # Keep LiveKit CLI / subprocess / worker on the same credentials as `Settings`.
    os.environ["LIVEKIT_URL"] = settings.livekit_url
    os.environ["LIVEKIT_API_KEY"] = settings.livekit_api_key
    os.environ["LIVEKIT_API_SECRET"] = settings.livekit_api_secret
    server.update_options(
        ws_url=settings.livekit_url,
        api_key=settings.livekit_api_key,
        api_secret=settings.livekit_api_secret,
    )
    cli.run_app(server)


if __name__ == "__main__":
    run_dev()
