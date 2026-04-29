# LiveKit + LangGraph + LangSmith (Complete Guide)

This app is a voice agent worker:

- **LiveKit Agents** handles room connection + audio session lifecycle.
- **LangGraph** handles reasoning (graph/tool flow) through `LLMAdapter`.
- **LangSmith** captures traces so you can inspect each voice turn.

Use this README for first-time setup, Cloud and Local LiveKit options, and an initial end-to-end test.

## What You Need

- Python **3.10+** (3.11 recommended)
- An [OpenAI API key](https://platform.openai.com/api-keys)
- One LiveKit option:
  - **LiveKit Cloud** project, or
  - **Local/self-hosted LiveKit server**
- Optional: [LangSmith API key](https://smith.langchain.com/settings) for traces

## Architecture In One Minute

1. User speaks in UI/client.
2. LiveKit streams audio to worker.
3. Worker runs:
   - STT: OpenAI transcription model
   - Reasoning: LangGraph via `langchain.LLMAdapter`
   - TTS: OpenAI speech model
4. Response returns as voice in the same room.
5. If tracing is enabled, run details appear in LangSmith.

## 1) Install

From repository root:

```powershell
cd c:\carley-ai\Langgraph_and_Langsmith
```

Create and activate virtual environment (use existing `venv` if already created):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install package:

```powershell
cd livekit_langgraph_app
pip install -e .
```

Optional dev dependencies:

```powershell
pip install -e ".[dev]"
```

## 2) Configure Environment

Create `.env` inside `livekit_langgraph_app`:

```powershell
copy .env.example .env
```

Required values:

```env
OPENAI_API_KEY=...
LIVEKIT_URL=...
LIVEKIT_API_KEY=...
LIVEKIT_API_SECRET=...
```

Recommended LangSmith values:

```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=...
LANGCHAIN_PROJECT=livekit-langgraph-demo
```

### LiveKit Cloud Configuration

Use LiveKit Cloud project settings:

- `LIVEKIT_URL` -> `wss://<your-project-url>.livekit.cloud`
- `LIVEKIT_API_KEY` -> API Key from Cloud dashboard
- `LIVEKIT_API_SECRET` -> API Secret from Cloud dashboard

Important:

- `Project ID` is **not** the API key.
- `SIP URI` is **not** used by this worker.
- If you see `401` errors, rotate/regenerate API key + secret and update `.env`.

### Local LiveKit Configuration

If you run your own LiveKit server:

```env
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret
```

Use whatever key/secret your local server is configured with.

## 3) Run The Worker

From `livekit_langgraph_app`:

```powershell
..\venv\Scripts\python.exe -m livekit_langgraph_app dev
```

Equivalent command:

```powershell
livekit-langgraph-agent dev
```

Healthy startup signs:

- `starting worker`
- plugin registration lines (`langchain`, `openai`, `silero`)
- no repeated connection warnings/errors

## 4) Talk To The Agent In UI

With worker running:

1. Open LiveKit Agent Console (or your Voice UI client).
2. Join a room using same LiveKit project/server.
3. Speak a short prompt: "Hi, who are you?"
4. Agent should respond in voice.

Behavior in current worker:

- Replies are intentionally concise for voice UX.
- It can perform simple arithmetic using the graph tool path.

## 5) LangSmith Initial Test (Important)

Goal: verify your voice turn is traced.

1. Ensure in `.env`:
   - `LANGCHAIN_TRACING_V2=true`
   - `LANGCHAIN_API_KEY` is valid
   - `LANGCHAIN_PROJECT` is set
2. Start worker and complete one voice interaction in UI.
3. Open [LangSmith](https://smith.langchain.com/).
4. Select project named in `LANGCHAIN_PROJECT`.
5. Confirm a new trace appears for that interaction.

Expected trace content:

- model call(s)
- tool/graph steps
- final assistant output

## 6) Quick Smoke Test (Graph Compiles)

This test does not connect to LiveKit or call OpenAI:

From repository root:

```powershell
$env:OPENAI_API_KEY="sk-test"
$env:LIVEKIT_URL="wss://example"
$env:LIVEKIT_API_KEY="x"
$env:LIVEKIT_API_SECRET="y"
pytest tests\test_graph_builds.py -q
```

## Common Errors And Fixes

### `ValueError: ws_url is required`

- `LIVEKIT_URL` is missing/empty in `.env`.

### `401 Invalid response status` from `/agent`

- API key/secret mismatch for that LiveKit URL.
- Regenerate key pair in same project/server and update `.env`.
- Stale `LIVEKIT_*` in **Windows User/System environment variables** used to override `.env`; this app now loads `livekit_langgraph_app/.env` with **override** so file values win. Still remove wrong system env vars if you deploy elsewhere.
- **`LIVEKIT_WORKER_TOKEN`** is only for LiveKit-hosted agent deployments. If it is set by mistake (wrong or empty), remove it from env / `.env` and retry.

### Worker starts but no voice response

- Confirm OpenAI key is valid.
- Confirm STT/TTS model names are supported by your account.
- Check client actually joined same LiveKit environment.
- If logs show `ChoiceDelta` / `content` / `bound method` / `llm_error`, the LangGraph stream hit a **langchain_core** vs LiveKit plugin mismatch; this repo applies `langgraph_livekit_hotfix` at startup (restart the worker after pulling changes).

### No traces in LangSmith

- Set `LANGCHAIN_TRACING_V2=true`.
- Check `LANGCHAIN_API_KEY` and `LANGCHAIN_PROJECT`.
- Perform a fresh turn after updating env.

## Project Files

- `src/livekit_langgraph_app/worker.py` - LiveKit worker entrypoint and voice session
- `src/livekit_langgraph_app/config.py` - environment settings and validation
- `src/livekit_langgraph_app/graph/` - LangGraph build/compile logic
- `.env.example` - environment template

## Notes For Safe Usage

- Never commit `.env` to git.
- API secrets are shown only once in some dashboards; store securely.
- Use separate projects/keys for development and production.
