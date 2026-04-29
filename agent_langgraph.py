"""Minimal LangGraph ReAct agent: LLM + one tool. Traces go to LangSmith when env vars are set."""

import os
import sys

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

load_dotenv()


@tool
def add(a: int, b: int) -> int:
    """Add two integers and return the sum."""
    return a + b


def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        print("Missing OPENAI_API_KEY. Copy .env.example to .env and set your key.", file=sys.stderr)
        sys.exit(1)

    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    graph = create_react_agent(model, tools=[add])

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="What is 17 + 25? You must use the add tool to compute it."
                )
            ]
        }
    )

    messages = result.get("messages", [])
    last = messages[-1] if messages else None
    if last is not None:
        print(last.content)
    else:
        print(result)


if __name__ == "__main__":
    main()
