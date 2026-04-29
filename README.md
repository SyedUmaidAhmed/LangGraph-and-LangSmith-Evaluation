# LangGraph + LangSmith — Team guide (v1)

Beginner-friendly reference for this **demo repo**: two small Python scripts that call OpenAI, with optional **LangSmith** tracing so you can inspect runs in the browser.

| Piece | What it is (in this repo) |
|-------|---------------------------|
| **LangGraph** | A ready-made **ReAct agent** (`create_react_agent`): the model can call a simple `add` tool in a loop until it answers. |
| **LangSmith** | An observability layer: when env vars are set, LLM and tool steps show up as traces at [smith.langchain.com](https://smith.langchain.com). |

This is **v1**: learning and smoke tests only, not production wiring.

---

## What you need

- **Python 3.10 or newer**
- An **[OpenAI API key](https://platform.openai.com/api-keys)** (required to run the scripts)
- Optional: **[LangSmith](https://smith.langchain.com/settings)** API key if the team wants shared traces in the UI

---

## First-time setup (Windows, PowerShell)

**1. Clone or open the repo folder**

```powershell
cd c:\carley-ai\Langgraph_and_Langsmith
```

**2. Create a virtual environment** (pick one folder name and stick with it)

```powershell
# Option A — common on this machine
python -m venv venv
.\venv\Scripts\Activate.ps1

# Option B — matches some docs elsewhere
# python -m venv .venv
# .\.venv\Scripts\Activate.ps1
```

If `Activate.ps1` is blocked, run once for your user:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**3. Install dependencies**

```powershell
pip install -r requirements.txt
```

**4. Configure secrets**

```powershell
copy .env.example .env
```

Edit **`.env`** (create it next to `requirements.txt`). **Do not commit `.env`** — it holds secrets.

| Variable | Required? | Purpose |
|----------|-----------|---------|
| `OPENAI_API_KEY` | **Yes** | Authenticates `ChatOpenAI` |
| `LANGCHAIN_TRACING_V2` | No | Set to `true` to send traces to LangSmith |
| `LANGCHAIN_API_KEY` | No | LangSmith API key |
| `LANGCHAIN_PROJECT` | No | Project name in LangSmith (groups runs) |

The scripts call `load_dotenv()`, so values in `.env` are picked up automatically when you run `python ...` from the project folder.

---

## Run the examples

With the venv **activated**:

```powershell
python agent_langgraph.py
python trace_langsmith.py
```

**What you should see**

- **`agent_langgraph.py`**: Prints the model’s final answer. It is prompted to use the **`add`** tool for `17 + 25`, so you may see tool use in LangSmith if tracing is on.
- **`trace_langsmith.py`**: Prints a short model reply. If `LANGCHAIN_API_KEY` and `LANGCHAIN_PROJECT` are set, it also prints a few **recent run IDs** from that project.

**LangSmith UI**

1. Open [smith.langchain.com](https://smith.langchain.com).
2. Open the project whose name matches `LANGCHAIN_PROJECT` in `.env`.
3. Open the latest run to see steps (LLM, tools, etc.).

---

## Repo layout (v1)

| File | Role |
|------|------|
| [requirements.txt](requirements.txt) | Python packages for LangGraph, OpenAI chat, LangSmith, dotenv |
| [.env.example](.env.example) | Template — copy to `.env` and fill in |
| [agent_langgraph.py](agent_langgraph.py) | LangGraph ReAct agent + demo `add` tool |
| [trace_langsmith.py](trace_langsmith.py) | `@traceable` call + optional `Client.list_runs` |

---

## Troubleshooting

| Problem | What to try |
|---------|-------------|
| `Missing OPENAI_API_KEY` | Fill `OPENAI_API_KEY` in `.env`, save, run again from the repo root. |
| `pip install` fails with **WinError 32** (file in use) | Close other terminals/IDE processes using the same `venv`, then run `pip install -r requirements.txt` again. |
| Wrong Python / packages not found | Confirm the prompt shows `(venv)` and `Get-Command python` points inside `...\venv\Scripts\python.exe`. |
| No traces in LangSmith | Set `LANGCHAIN_TRACING_V2=true`, `LANGCHAIN_API_KEY`, and `LANGCHAIN_PROJECT`, then run a script again. |

---

## Customizing (still v1)

- **Change the question**: edit the `HumanMessage(content=...)` string in `agent_langgraph.py`, or the string passed to `ask_model(...)` in `trace_langsmith.py`.
- **Change the model**: edit `ChatOpenAI(model="gpt-4o-mini", ...)` in either file (use a model your OpenAI account can call).

For deeper LangGraph patterns (custom graphs, memory, deployment), treat this repo as a starting point and follow the official docs from there.
