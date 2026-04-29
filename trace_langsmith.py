"""LangSmith: explicit @traceable span plus optional Client listing of recent runs."""

import os
import sys

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langsmith import Client, traceable

load_dotenv()


@traceable(name="demo_llm_call", run_type="chain")
def ask_model(question: str) -> str:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    return llm.invoke(question).content


def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        print("Missing OPENAI_API_KEY. Copy .env.example to .env and set your key.", file=sys.stderr)
        sys.exit(1)

    answer = ask_model("Reply with exactly one short friendly sentence.")
    print(answer)

    api_key = os.getenv("LANGCHAIN_API_KEY")
    project = os.getenv("LANGCHAIN_PROJECT")
    if not api_key or not project:
        print(
            "\nTip: set LANGCHAIN_API_KEY and LANGCHAIN_PROJECT in .env to list recent runs here "
            "and to see traces at https://smith.langchain.com"
        )
        return

    client = Client(api_key=api_key)
    print(f"\nRecent runs (up to 5) in project {project!r}:")
    try:
        for run in client.list_runs(project_name=project, limit=5):
            print(f"  - {run.id}  name={run.name!r}")
    except Exception as exc:
        print(f"  (could not list runs: {exc})")


if __name__ == "__main__":
    main()
