"""Local web UI for the same LangGraph ReAct agent as agent_langgraph.py (add tool + gpt-4o-mini)."""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field

# Repo root .env (parent of chat_ui/)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

static_dir = Path(__file__).resolve().parent / "static"


@tool
def add(a: int, b: int) -> int:
    """Add two integers and return the sum."""
    return a + b


def _build_graph():
    if not os.getenv("OPENAI_API_KEY"):
        print(
            "Missing OPENAI_API_KEY. Copy .env.example to .env in the repo root.",
            file=sys.stderr,
        )
        sys.exit(1)
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    checkpointer = MemorySaver()
    return create_react_agent(model, tools=[add], checkpointer=checkpointer)


graph = _build_graph()

app = FastAPI(title="LangGraph chat demo")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatBody(BaseModel):
    message: str = Field(..., min_length=1, max_length=8000)
    thread_id: str | None = Field(None, description="Stable id per conversation; omit to start fresh server-side.")


class ChatResponse(BaseModel):
    reply: str
    thread_id: str


@app.get("/")
def index_page():
    return FileResponse(static_dir / "index.html")


@app.post("/api/chat", response_model=ChatResponse)
def chat(body: ChatBody) -> ChatResponse:
    text = body.message.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Empty message")
    thread_id = body.thread_id or str(uuid.uuid4())
    result = graph.invoke(
        {"messages": [HumanMessage(content=text)]},
        config={"configurable": {"thread_id": thread_id}},
    )
    messages = result.get("messages", [])
    reply = ""
    for m in reversed(messages):
        if isinstance(m, AIMessage) and m.content:
            reply = m.content if isinstance(m.content, str) else str(m.content)
            break
    if not reply:
        reply = "(No assistant text returned.)"
    return ChatResponse(reply=reply, thread_id=thread_id)


app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
