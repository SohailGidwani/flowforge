# FlowForge — Open-Source Agent Model Arena

## Architecture & Build Plan

**Tagline:** *"Which open-source model is actually best for agent tasks? Find out live."*

**Author:** Sohail | **Timeline:** 2–3 weeks | **Stack:** Python/Flask + Redis + Celery + PostgreSQL + WebSockets

---

## 1. Project Overview

FlowForge is a production-grade platform where users submit tasks and watch multiple LLMs race to complete them as agents — in real time. Each model follows an agentic loop (think → tool-call → observe → repeat), and the platform tracks execution traces, cost proxies, latency, correctness, and token usage.

Results aggregate into a public leaderboard and research dashboard, producing empirical benchmarking data on open-source/free LLMs for agentic task completion.

### Core User Flow

1. User submits a task (free-form or picks from curated challenges)
2. Platform dispatches task to 4–6 models simultaneously via Celery workers
3. Each model enters an agentic loop with access to tools (web search, calculator, code exec, Wikipedia)
4. User watches real-time execution traces streamed via WebSockets
5. Platform auto-scores each run (correctness, steps, time, tokens)
6. Results feed into public leaderboard + research analytics

---

## 2. Model Providers (All Free Tier)

| Provider | Models | Free Tier Limits | Integration |
|----------|--------|------------------|-------------|
| **Groq** | Llama 3.3 70B, Llama 3.1 8B, Mixtral 8x7B, Gemma 2 9B | 30 req/min, 14,400 req/day | REST API |
| **Google Gemini** | Gemini 2.0 Flash, Gemini 1.5 Flash | 15 req/min, 1,500 req/day | google-genai SDK |
| **HuggingFace Inference** | Mistral 7B, Phi-3 Mini, Qwen 2.5 7B, various | Rate-limited free tier | huggingface_hub SDK |
| **Ollama (local)** | Any GGUF model — Llama 3.1 8B, Mistral 7B, Phi-3, Gemma 2 | Unlimited (local) | REST API (localhost:11434) |

### API Key Setup

```bash
# .env file (NEVER commit this)
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
GEMINI_API_KEY=AIzaSyxxxxxxxxxxxxxxxxx
HF_API_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxx
OLLAMA_BASE_URL=http://host.docker.internal:11434  # For Docker → host Ollama
```

**Where to get keys:**
- **Groq:** https://console.groq.com/keys (sign up → free key instantly)
- **Gemini:** https://aistudio.google.com/apikey (Google AI Studio → create key)
- **HuggingFace:** https://huggingface.co/settings/tokens (Settings → Access Tokens → create with "Inference" scope)
- **Ollama:** No key needed. Install from https://ollama.com, then `ollama pull llama3.1:8b`

---

## 3. System Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                        FRONTEND                                 │
│  React/Vite SPA (or Jinja2+HTMX for speed)                    │
│  ┌──────────┐ ┌──────────────┐ ┌────────────┐ ┌────────────┐  │
│  │ Task     │ │ Live Race    │ │ Leaderboard│ │ Research    │  │
│  │ Submitter│ │ Dashboard    │ │            │ │ Dashboard   │  │
│  └────┬─────┘ └──────┬───────┘ └─────┬──────┘ └─────┬──────┘  │
│       │              │ WebSocket      │              │          │
└───────┼──────────────┼───────────────┼──────────────┼──────────┘
        │              │               │              │
┌───────┼──────────────┼───────────────┼──────────────┼──────────┐
│       ▼              ▼               ▼              ▼          │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  FLASK API SERVER                        │   │
│  │  /api/tasks      POST - submit task                     │   │
│  │  /api/tasks/:id  GET  - get task + results              │   │
│  │  /api/leaderboard GET - aggregated scores               │   │
│  │  /api/research    GET - analytics data                  │   │
│  │  /ws/race/:id     WS  - live execution stream           │   │
│  └────────┬────────────────────────────────┬───────────────┘   │
│           │                                │                   │
│           ▼                                ▼                   │
│  ┌────────────────┐               ┌────────────────┐          │
│  │   PostgreSQL   │               │     Redis      │          │
│  │                │               │                │          │
│  │  - tasks       │               │  - Celery      │          │
│  │  - runs        │               │    broker      │          │
│  │  - steps       │               │  - Pub/Sub for │          │
│  │  - scores      │               │    WebSocket   │          │
│  │  - models      │               │  - Rate limit  │          │
│  │  - challenges  │               │    counters    │          │
│  └────────────────┘               └───────┬────────┘          │
│                                           │                   │
│           ┌───────────────────────────────┘                   │
│           ▼                                                   │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │              CELERY WORKERS (concurrent)                 │  │
│  │                                                         │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │  │
│  │  │ Groq     │ │ Gemini   │ │ HuggingF │ │ Ollama   │   │  │
│  │  │ Worker   │ │ Worker   │ │ Worker   │ │ Worker   │   │  │
│  │  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘   │  │
│  │       │            │            │            │          │  │
│  │       ▼            ▼            ▼            ▼          │  │
│  │  ┌──────────────────────────────────────────────────┐   │  │
│  │  │            AGENT EXECUTION ENGINE                 │   │  │
│  │  │                                                  │   │  │
│  │  │  Loop: Think → Select Tool → Execute → Observe   │   │  │
│  │  │        ↓ publish each step to Redis Pub/Sub      │   │  │
│  │  │                                                  │   │  │
│  │  │  Tools: calculator, web_search (via DuckDuckGo), │   │  │
│  │  │         wikipedia, python_exec (sandboxed),      │   │  │
│  │  │         string_tools                             │   │  │
│  │  └──────────────────────────────────────────────────┘   │  │
│  └─────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

---

## 4. Project Structure

```
flowforge/
├── docker-compose.yml          # Full stack orchestration
├── Dockerfile                  # Flask app + Celery workers
├── Makefile                    # Dev commands (make run, make test, etc.)
├── .env.example                # Template for API keys
├── requirements.txt
├── README.md
│
├── app/
│   ├── __init__.py             # Flask app factory
│   ├── config.py               # Config from env vars
│   ├── extensions.py           # DB, Redis, Celery, SocketIO init
│   │
│   ├── models/                 # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── task.py             # Task submitted by user
│   │   ├── run.py              # One model's attempt at a task
│   │   ├── step.py             # Individual agent step within a run
│   │   ├── score.py            # Scoring results for a run
│   │   ├── challenge.py        # Curated challenge tasks
│   │   └── model_config.py     # Model registry & provider config
│   │
│   ├── api/                    # Flask Blueprints
│   │   ├── __init__.py
│   │   ├── tasks.py            # POST /api/tasks, GET /api/tasks/:id
│   │   ├── leaderboard.py      # GET /api/leaderboard
│   │   ├── research.py         # GET /api/research/analytics
│   │   ├── challenges.py       # GET /api/challenges
│   │   └── models.py           # GET /api/models (available models)
│   │
│   ├── websocket/              # Socket.IO event handlers
│   │   ├── __init__.py
│   │   └── race.py             # Real-time race streaming
│   │
│   ├── engine/                 # Core agent execution engine
│   │   ├── __init__.py
│   │   ├── agent.py            # ReAct agent loop (provider-agnostic)
│   │   ├── tools/              # Agent tools
│   │   │   ├── __init__.py
│   │   │   ├── base.py         # BaseTool abstract class
│   │   │   ├── calculator.py
│   │   │   ├── web_search.py   # DuckDuckGo (free, no key)
│   │   │   ├── wikipedia.py
│   │   │   ├── python_exec.py  # Sandboxed code execution
│   │   │   └── string_tools.py # String manipulation utilities
│   │   │
│   │   ├── providers/          # LLM provider adapters
│   │   │   ├── __init__.py
│   │   │   ├── base.py         # BaseProvider abstract class
│   │   │   ├── groq.py
│   │   │   ├── gemini.py
│   │   │   ├── huggingface.py
│   │   │   └── ollama.py
│   │   │
│   │   ├── scoring.py          # Auto-scoring engine
│   │   └── prompts.py          # System prompts for ReAct agent
│   │
│   ├── workers/                # Celery task definitions
│   │   ├── __init__.py
│   │   ├── race.py             # Orchestrate a full race
│   │   └── run_agent.py        # Execute single model run
│   │
│   └── utils/
│       ├── rate_limiter.py     # Redis-based per-provider rate limiting
│       ├── token_counter.py    # Approximate token counting
│       └── sanitizer.py        # Input sanitization
│
├── frontend/                   # React + Vite (or HTMX)
│   ├── package.json
│   ├── vite.config.js
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── Home.jsx        # Task submission
│   │   │   ├── Race.jsx        # Live race view
│   │   │   ├── Leaderboard.jsx
│   │   │   └── Research.jsx
│   │   ├── components/
│   │   │   ├── TaskForm.jsx
│   │   │   ├── RaceTrack.jsx   # Real-time trace viewer
│   │   │   ├── ModelCard.jsx
│   │   │   ├── StepTrace.jsx   # Individual agent step
│   │   │   └── ScoreChart.jsx
│   │   └── hooks/
│   │       └── useSocket.js    # WebSocket hook
│   └── Dockerfile              # Nginx serving built frontend
│
├── migrations/                 # Alembic migrations
│   └── versions/
│
├── seeds/                      # Seed data
│   ├── challenges.json         # Curated challenge tasks
│   └── models.json             # Model registry
│
├── tests/
│   ├── test_agent.py
│   ├── test_providers.py
│   ├── test_scoring.py
│   └── test_api.py
│
└── docs/                       # Research documentation
    ├── methodology.md          # How the benchmarking works
    ├── findings.md             # Ongoing research findings
    └── architecture.md         # This document
```

---

## 5. Database Schema

```sql
-- Model registry
CREATE TABLE model_configs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,         -- "Llama 3.3 70B"
    provider VARCHAR(50) NOT NULL,      -- "groq" | "gemini" | "huggingface" | "ollama"
    model_id VARCHAR(100) NOT NULL,     -- "llama-3.3-70b-versatile" (provider-specific)
    is_active BOOLEAN DEFAULT TRUE,
    context_window INT,
    cost_per_1k_input FLOAT DEFAULT 0,  -- For cost tracking (0 for free)
    cost_per_1k_output FLOAT DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

-- User-submitted tasks
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prompt TEXT NOT NULL,
    task_type VARCHAR(50),              -- "reasoning" | "research" | "code" | "math" | "general"
    challenge_id INT REFERENCES challenges(id),  -- NULL if user-submitted
    status VARCHAR(20) DEFAULT 'pending',  -- pending | running | completed | failed
    created_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP,
    ip_hash VARCHAR(64)                 -- Privacy-preserving rate limiting
);

-- One model's attempt at a task
CREATE TABLE runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    model_config_id INT NOT NULL REFERENCES model_configs(id),
    status VARCHAR(20) DEFAULT 'pending',  -- pending | running | completed | failed | timeout
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    final_answer TEXT,
    total_tokens_in INT DEFAULT 0,
    total_tokens_out INT DEFAULT 0,
    total_steps INT DEFAULT 0,
    error_message TEXT,
    INDEX idx_runs_task (task_id),
    INDEX idx_runs_model (model_config_id)
);

-- Individual agent steps within a run
CREATE TABLE steps (
    id SERIAL PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    step_number INT NOT NULL,
    step_type VARCHAR(20) NOT NULL,     -- "think" | "tool_call" | "tool_result" | "answer"
    content TEXT,                        -- The actual thought/action/result
    tool_name VARCHAR(50),              -- NULL for think/answer steps
    tool_input TEXT,                     -- JSON of tool arguments
    tool_output TEXT,                    -- JSON of tool result
    tokens_in INT DEFAULT 0,
    tokens_out INT DEFAULT 0,
    latency_ms INT,                     -- Time for this step
    created_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_steps_run (run_id)
);

-- Scoring results
CREATE TABLE scores (
    id SERIAL PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES runs(id) ON DELETE CASCADE UNIQUE,
    correctness FLOAT,                  -- 0.0 - 1.0 (LLM-as-judge or exact match)
    efficiency_score FLOAT,             -- Fewer steps + fewer tokens = higher
    latency_score FLOAT,                -- Faster = higher
    tool_accuracy FLOAT,                -- % of tool calls that were useful
    overall_score FLOAT,                -- Weighted composite
    judge_reasoning TEXT,               -- LLM judge's explanation (if used)
    scored_at TIMESTAMP DEFAULT NOW()
);

-- Curated challenge tasks
CREATE TABLE challenges (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    prompt TEXT NOT NULL,
    category VARCHAR(50) NOT NULL,      -- "math" | "research" | "reasoning" | "code" | "multi-step"
    difficulty VARCHAR(20),             -- "easy" | "medium" | "hard"
    expected_answer TEXT,               -- For auto-scoring
    expected_answer_type VARCHAR(20),   -- "exact" | "contains" | "semantic" | "open"
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Materialized view for leaderboard (refresh periodically)
CREATE MATERIALIZED VIEW leaderboard AS
SELECT
    mc.id AS model_id,
    mc.name AS model_name,
    mc.provider,
    COUNT(s.id) AS total_runs,
    AVG(s.overall_score) AS avg_score,
    AVG(s.correctness) AS avg_correctness,
    AVG(s.efficiency_score) AS avg_efficiency,
    AVG(s.latency_score) AS avg_latency,
    AVG(r.total_tokens_in + r.total_tokens_out) AS avg_tokens,
    AVG(EXTRACT(EPOCH FROM (r.completed_at - r.started_at))) AS avg_time_seconds
FROM model_configs mc
JOIN runs r ON r.model_config_id = mc.id AND r.status = 'completed'
JOIN scores s ON s.run_id = r.id
GROUP BY mc.id, mc.name, mc.provider;
```

---

## 6. Core Engine Design

### 6.1 Provider Abstraction Layer

```python
# app/engine/providers/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class LLMResponse:
    content: str
    tokens_in: int
    tokens_out: int
    latency_ms: float
    raw_response: dict = None

class BaseProvider(ABC):
    """Every provider implements this interface."""

    @abstractmethod
    def chat(self, messages: list[dict], temperature: float = 0.0) -> LLMResponse:
        """Send messages and get a response."""
        pass

    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def model_id(self) -> str:
        pass
```

```python
# app/engine/providers/groq.py
import httpx
from .base import BaseProvider, LLMResponse

class GroqProvider(BaseProvider):
    BASE_URL = "https://api.groq.com/openai/v1/chat/completions"

    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        self.api_key = api_key
        self.model = model
        self.client = httpx.Client(timeout=60.0)

    def chat(self, messages, temperature=0.0):
        import time
        start = time.time()
        resp = self.client.post(
            self.BASE_URL,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.model, "messages": messages, "temperature": temperature}
        )
        elapsed = (time.time() - start) * 1000
        data = resp.json()
        return LLMResponse(
            content=data["choices"][0]["message"]["content"],
            tokens_in=data["usage"]["prompt_tokens"],
            tokens_out=data["usage"]["completion_tokens"],
            latency_ms=elapsed,
            raw_response=data,
        )

    def name(self): return f"Groq/{self.model}"
    def model_id(self): return self.model
```

### 6.2 ReAct Agent Loop

```python
# app/engine/agent.py
import json
import re
from app.engine.providers.base import BaseProvider

REACT_SYSTEM_PROMPT = """You are a helpful assistant that solves tasks step by step.

You have access to these tools:
{tool_descriptions}

To use a tool, respond in EXACTLY this format:
Thought: <your reasoning about what to do next>
Action: <tool_name>
Action Input: <input to the tool>

When you have the final answer, respond with:
Thought: <your final reasoning>
Final Answer: <your answer>

Always think before acting. Be concise."""

class AgentExecutor:
    MAX_STEPS = 10

    def __init__(self, provider: BaseProvider, tools: list, on_step=None):
        self.provider = provider
        self.tools = {t.name: t for t in tools}
        self.on_step = on_step  # Callback for real-time streaming

    def run(self, task: str) -> dict:
        tool_desc = "\n".join(f"- {t.name}: {t.description}" for t in self.tools.values())
        system = REACT_SYSTEM_PROMPT.format(tool_descriptions=tool_desc)

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": task},
        ]

        steps = []
        for step_num in range(self.MAX_STEPS):
            response = self.provider.chat(messages)

            # Parse the response
            text = response.content
            parsed = self._parse_response(text)

            if parsed["type"] == "final_answer":
                step = {
                    "step_number": step_num + 1,
                    "step_type": "answer",
                    "content": parsed["thought"],
                    "answer": parsed["answer"],
                    "tokens_in": response.tokens_in,
                    "tokens_out": response.tokens_out,
                    "latency_ms": response.latency_ms,
                }
                steps.append(step)
                if self.on_step:
                    self.on_step(step)
                return {"status": "completed", "answer": parsed["answer"], "steps": steps}

            elif parsed["type"] == "tool_call":
                # Record think + tool call
                step = {
                    "step_number": step_num + 1,
                    "step_type": "tool_call",
                    "content": parsed["thought"],
                    "tool_name": parsed["action"],
                    "tool_input": parsed["action_input"],
                    "tokens_in": response.tokens_in,
                    "tokens_out": response.tokens_out,
                    "latency_ms": response.latency_ms,
                }

                # Execute the tool
                tool = self.tools.get(parsed["action"])
                if tool:
                    tool_result = tool.execute(parsed["action_input"])
                else:
                    tool_result = f"Error: Unknown tool '{parsed['action']}'"

                step["tool_output"] = tool_result
                steps.append(step)
                if self.on_step:
                    self.on_step(step)

                # Feed result back to the model
                messages.append({"role": "assistant", "content": text})
                messages.append({"role": "user", "content": f"Observation: {tool_result}"})

            else:
                # Model didn't follow format — nudge it
                messages.append({"role": "assistant", "content": text})
                messages.append({"role": "user", "content": "Please respond with either a tool action or a Final Answer."})

        return {"status": "max_steps_exceeded", "answer": None, "steps": steps}

    def _parse_response(self, text: str) -> dict:
        if "Final Answer:" in text:
            thought = text.split("Final Answer:")[0].replace("Thought:", "").strip()
            answer = text.split("Final Answer:")[1].strip()
            return {"type": "final_answer", "thought": thought, "answer": answer}

        action_match = re.search(r"Action:\s*(.+)", text)
        input_match = re.search(r"Action Input:\s*(.+)", text, re.DOTALL)
        thought_match = re.search(r"Thought:\s*(.+?)(?=Action:)", text, re.DOTALL)

        if action_match:
            return {
                "type": "tool_call",
                "thought": thought_match.group(1).strip() if thought_match else "",
                "action": action_match.group(1).strip(),
                "action_input": input_match.group(1).strip() if input_match else "",
            }

        return {"type": "unparseable", "content": text}
```

### 6.3 Tool Interface

```python
# app/engine/tools/base.py
from abc import ABC, abstractmethod

class BaseTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @abstractmethod
    def execute(self, input_str: str) -> str: ...

# app/engine/tools/calculator.py
class CalculatorTool(BaseTool):
    name = "calculator"
    description = "Evaluate a mathematical expression. Input: a math expression like '2 + 2' or 'sqrt(144)'"

    def execute(self, input_str: str) -> str:
        try:
            # Safe math eval (no builtins)
            import ast, math
            allowed = {k: v for k, v in math.__dict__.items() if not k.startswith('_')}
            result = eval(input_str, {"__builtins__": {}}, allowed)
            return str(result)
        except Exception as e:
            return f"Error: {e}"

# app/engine/tools/web_search.py
class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the web for current information. Input: search query string"

    def execute(self, input_str: str) -> str:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(input_str, max_results=3))
        if not results:
            return "No results found."
        return "\n".join(f"- {r['title']}: {r['body']}" for r in results)

# app/engine/tools/wikipedia.py
class WikipediaTool(BaseTool):
    name = "wikipedia"
    description = "Look up a Wikipedia article. Input: article topic/title"

    def execute(self, input_str: str) -> str:
        import wikipedia
        try:
            page = wikipedia.page(input_str, auto_suggest=True)
            return page.summary[:1000]
        except wikipedia.exceptions.DisambiguationError as e:
            return f"Disambiguation: {', '.join(e.options[:5])}"
        except wikipedia.exceptions.PageError:
            return f"No Wikipedia page found for '{input_str}'"
```

---

## 7. Celery Worker Design

```python
# app/workers/run_agent.py
from celery import shared_task
from app.extensions import db, redis_client
from app.models.run import Run
from app.models.step import Step
from app.engine.agent import AgentExecutor
from app.engine.providers import get_provider
from app.engine.tools import get_all_tools
import json

@shared_task(bind=True, max_retries=1, soft_time_limit=120, time_limit=150)
def execute_run(self, run_id: str, task_prompt: str, model_config_id: int):
    """Execute a single agent run for one model."""
    run = Run.query.get(run_id)
    run.status = "running"
    run.started_at = db.func.now()
    db.session.commit()

    # Real-time step callback — publishes to Redis Pub/Sub
    def on_step(step_data):
        step_data["run_id"] = run_id
        step_data["model_name"] = provider.name()
        redis_client.publish(
            f"race:{run.task_id}",
            json.dumps(step_data)
        )
        # Also persist to DB
        db_step = Step(run_id=run_id, **{k: v for k, v in step_data.items()
                                          if k in Step.__table__.columns})
        db.session.add(db_step)
        db.session.commit()

    try:
        provider = get_provider(model_config_id)
        tools = get_all_tools()
        agent = AgentExecutor(provider=provider, tools=tools, on_step=on_step)
        result = agent.run(task_prompt)

        run.status = "completed" if result["status"] == "completed" else "failed"
        run.final_answer = result.get("answer")
        run.total_steps = len(result["steps"])
        run.total_tokens_in = sum(s.get("tokens_in", 0) for s in result["steps"])
        run.total_tokens_out = sum(s.get("tokens_out", 0) for s in result["steps"])
        run.completed_at = db.func.now()

    except Exception as e:
        run.status = "failed"
        run.error_message = str(e)
        run.completed_at = db.func.now()

    db.session.commit()
    return run.status


# app/workers/race.py
from celery import group, shared_task

@shared_task
def start_race(task_id: str, task_prompt: str, model_config_ids: list[int]):
    """Dispatch parallel agent runs for all selected models."""
    from app.models.run import Run
    from app.extensions import db

    runs = []
    for mc_id in model_config_ids:
        run = Run(task_id=task_id, model_config_id=mc_id, status="pending")
        db.session.add(run)
        runs.append(run)
    db.session.commit()

    # Launch all runs in parallel using Celery group
    job = group(
        execute_run.s(str(r.id), task_prompt, r.model_config_id)
        for r in runs
    )
    job.apply_async()
```

---

## 8. WebSocket (Real-Time Race Streaming)

```python
# app/websocket/race.py
from flask_socketio import SocketIO, join_room, emit
from app.extensions import redis_client
import json, threading

socketio = SocketIO()

@socketio.on("join_race")
def handle_join(data):
    task_id = data["task_id"]
    join_room(task_id)
    emit("joined", {"task_id": task_id})

def redis_listener():
    """Background thread: subscribes to Redis and forwards to WebSocket rooms."""
    pubsub = redis_client.pubsub()
    pubsub.psubscribe("race:*")

    for message in pubsub.listen():
        if message["type"] == "pmessage":
            channel = message["channel"]
            if isinstance(channel, bytes):
                channel = channel.decode()
            task_id = channel.split(":", 1)[1]
            data = json.loads(message["data"])
            socketio.emit("step_update", data, room=task_id)

# Start listener when app initializes
def init_ws(app):
    socketio.init_app(app, cors_allowed_origins="*", message_queue="redis://redis:6379")
    thread = threading.Thread(target=redis_listener, daemon=True)
    thread.start()
```

---

## 9. Rate Limiting (Critical for Free Tiers)

```python
# app/utils/rate_limiter.py
import time
from app.extensions import redis_client

PROVIDER_LIMITS = {
    "groq":       {"rpm": 30, "rpd": 14400},
    "gemini":     {"rpm": 15, "rpd": 1500},
    "huggingface": {"rpm": 10, "rpd": 1000},
    "ollama":     {"rpm": 999, "rpd": 999999},  # Unlimited local
}

class RateLimiter:
    def __init__(self, provider: str):
        self.provider = provider
        self.limits = PROVIDER_LIMITS.get(provider, {"rpm": 10, "rpd": 1000})

    def acquire(self) -> bool:
        """Returns True if request is allowed, False if rate limited."""
        now = time.time()
        minute_key = f"rl:{self.provider}:min:{int(now // 60)}"
        day_key = f"rl:{self.provider}:day:{int(now // 86400)}"

        pipe = redis_client.pipeline()
        pipe.incr(minute_key)
        pipe.expire(minute_key, 120)
        pipe.incr(day_key)
        pipe.expire(day_key, 172800)
        results = pipe.execute()

        min_count = results[0]
        day_count = results[2]

        return min_count <= self.limits["rpm"] and day_count <= self.limits["rpd"]

    def wait_if_needed(self):
        """Block until rate limit allows a request."""
        while not self.acquire():
            time.sleep(2)
```

---

## 10. Docker Setup

```yaml
# docker-compose.yml
version: "3.9"

services:
  web:
    build: .
    ports:
      - "5000:5000"
    env_file: .env
    depends_on:
      - db
      - redis
    volumes:
      - ./app:/app/app        # Hot reload in dev
    command: >
      gunicorn --worker-class eventlet -w 1 -b 0.0.0.0:5000
      "app:create_app()"

  worker:
    build: .
    env_file: .env
    depends_on:
      - db
      - redis
    command: celery -A app.celery_app worker --loglevel=info --concurrency=6

  beat:
    build: .
    env_file: .env
    depends_on:
      - redis
    command: celery -A app.celery_app beat --loglevel=info

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: flowforge
      POSTGRES_USER: flowforge
      POSTGRES_PASSWORD: ${DB_PASSWORD:-flowforge_dev}
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - web

volumes:
  pgdata:
```

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=app
ENV PYTHONUNBUFFERED=1

EXPOSE 5000
```

```
# requirements.txt
flask==3.1.*
flask-sqlalchemy==3.1.*
flask-migrate==4.0.*
flask-socketio==5.3.*
flask-cors==4.0.*
celery[redis]==5.3.*
redis==5.0.*
psycopg2-binary==2.9.*
gunicorn==21.2.*
eventlet==0.36.*
httpx==0.27.*
google-genai==1.0.*
huggingface-hub==0.26.*
duckduckgo-search==6.3.*
wikipedia==1.4.*
python-dotenv==1.0.*
```

---

## 11. Scoring Engine

```python
# app/engine/scoring.py

def score_run(run, expected_answer=None, expected_type="open"):
    """Score a completed run on multiple dimensions."""
    from app.models.step import Step

    steps = Step.query.filter_by(run_id=run.id).order_by(Step.step_number).all()
    total_time = (run.completed_at - run.started_at).total_seconds() if run.completed_at else 999

    # 1. Correctness (0.0 - 1.0)
    if expected_type == "exact" and expected_answer:
        correctness = 1.0 if run.final_answer and expected_answer.lower().strip() in run.final_answer.lower().strip() else 0.0
    elif expected_type == "contains" and expected_answer:
        correctness = 1.0 if run.final_answer and expected_answer.lower() in run.final_answer.lower() else 0.0
    else:
        correctness = 0.5  # Default for open-ended (can add LLM-as-judge later)

    # 2. Efficiency (fewer steps + tokens = better)
    max_steps = 10
    step_score = max(0, 1.0 - (len(steps) / max_steps))
    token_score = max(0, 1.0 - (run.total_tokens_in + run.total_tokens_out) / 10000)
    efficiency = 0.5 * step_score + 0.5 * token_score

    # 3. Latency (faster = better, log scale)
    import math
    latency_score = max(0, 1.0 - math.log10(max(total_time, 0.1)) / 3)  # 1000s = 0

    # 4. Tool accuracy (% of tool calls that produced useful results)
    tool_steps = [s for s in steps if s.step_type == "tool_call"]
    if tool_steps:
        useful_tools = sum(1 for s in tool_steps if s.tool_output and "Error" not in s.tool_output)
        tool_accuracy = useful_tools / len(tool_steps)
    else:
        tool_accuracy = 1.0  # No tools needed = fine

    # Overall weighted score
    overall = (
        0.40 * correctness +
        0.25 * efficiency +
        0.20 * latency_score +
        0.15 * tool_accuracy
    )

    return {
        "correctness": round(correctness, 3),
        "efficiency_score": round(efficiency, 3),
        "latency_score": round(latency_score, 3),
        "tool_accuracy": round(tool_accuracy, 3),
        "overall_score": round(overall, 3),
    }
```

---

## 12. Seed Data — Curated Challenges

```json
[
  {
    "title": "Multi-step Math",
    "prompt": "What is the square root of the sum of the first 10 prime numbers?",
    "category": "math",
    "difficulty": "easy",
    "expected_answer": "10.198",
    "expected_answer_type": "contains"
  },
  {
    "title": "Current Events Research",
    "prompt": "Who is the current Secretary-General of the United Nations and when did their term begin?",
    "category": "research",
    "difficulty": "easy",
    "expected_answer": "António Guterres",
    "expected_answer_type": "contains"
  },
  {
    "title": "Multi-hop Reasoning",
    "prompt": "What is the population of the country where the company that created the Python programming language is headquartered?",
    "category": "reasoning",
    "difficulty": "medium",
    "expected_answer": "Netherlands",
    "expected_answer_type": "contains"
  },
  {
    "title": "Code Generation",
    "prompt": "Write a Python function that checks if a number is a palindrome, then use it to find all palindrome numbers between 100 and 999.",
    "category": "code",
    "difficulty": "medium",
    "expected_answer_type": "open"
  },
  {
    "title": "Complex Research",
    "prompt": "Compare the GDP per capita of the three largest economies in the world. Which one has grown the most in the last decade?",
    "category": "research",
    "difficulty": "hard",
    "expected_answer_type": "open"
  }
]
```

---

## 13. Day-by-Day Build Plan (14 Days)

### Phase 1: Foundation (Days 1–3)

**Day 1 — Skeleton + Docker**
- [ ] `git init`, set up repo with `.gitignore`, `README.md`
- [ ] Create `docker-compose.yml` with Postgres, Redis, Flask, Celery
- [ ] Flask app factory with config, extensions, health check endpoint
- [ ] Verify `docker compose up` runs clean
- [ ] Set up Alembic for migrations

**Day 2 — Database + Models**
- [ ] Define all SQLAlchemy models (Task, Run, Step, Score, ModelConfig, Challenge)
- [ ] Create and run initial migration
- [ ] Seed `model_configs` table with all providers/models
- [ ] Seed `challenges` table with 5–8 curated tasks
- [ ] Test: verify all tables exist, seeds load

**Day 3 — Provider Layer**
- [ ] Implement `BaseProvider` abstract class
- [ ] Implement `GroqProvider` with real API calls
- [ ] Implement `GeminiProvider`
- [ ] Implement `HuggingFaceProvider`
- [ ] Implement `OllamaProvider`
- [ ] Write integration tests: each provider can answer "What is 2+2?"
- [ ] Implement `RateLimiter` with Redis

### Phase 2: Agent Engine (Days 4–6)

**Day 4 — Tools**
- [ ] Implement `BaseTool`, `CalculatorTool`, `WebSearchTool`, `WikipediaTool`
- [ ] Write unit tests for each tool
- [ ] Implement `StringTools` (word count, etc.)
- [ ] Test: tools work standalone

**Day 5 — ReAct Agent**
- [ ] Implement `AgentExecutor` with ReAct prompt
- [ ] Test with Groq + calculator: "What is sqrt(144) + 10?"
- [ ] Test with Gemini + web search: "Who won the latest Super Bowl?"
- [ ] Handle edge cases: unparseable responses, timeouts, tool errors
- [ ] Add step-level token/latency tracking

**Day 6 — Celery Workers**
- [ ] Implement `execute_run` task with real-time Redis Pub/Sub
- [ ] Implement `start_race` task with Celery `group` for parallel execution
- [ ] Test: submit a task, see 4 models run in parallel via `celery -A app.celery_app worker`
- [ ] Add timeout handling (soft_time_limit=120s)

### Phase 3: API + WebSocket (Days 7–9)

**Day 7 — REST API**
- [ ] `POST /api/tasks` — submit task, trigger race
- [ ] `GET /api/tasks/:id` — get task with all runs and steps
- [ ] `GET /api/challenges` — list curated challenges
- [ ] `GET /api/models` — list active models
- [ ] Test with curl / Postman

**Day 8 — WebSocket + Live Streaming**
- [ ] Set up Flask-SocketIO with Redis message queue
- [ ] Implement `join_race` event handler
- [ ] Implement Redis→WebSocket bridge (background listener thread)
- [ ] Test: open two browser tabs, submit task, see steps stream live
- [ ] Add race completion event (all runs done)

**Day 9 — Scoring + Leaderboard API**
- [ ] Implement scoring engine
- [ ] Auto-score runs on completion (Celery signal or post-run hook)
- [ ] `GET /api/leaderboard` — aggregated model scores
- [ ] `GET /api/research/analytics` — detailed stats (by category, by model, over time)
- [ ] Create materialized view, add periodic refresh

### Phase 4: Frontend (Days 10–12)

**Day 10 — Setup + Task Submission**
- [ ] Vite + React + TailwindCSS scaffold
- [ ] Home page with task input form
- [ ] Challenge picker (grid of curated tasks)
- [ ] API integration: submit task, redirect to race page

**Day 11 — Live Race Dashboard**
- [ ] Race page with WebSocket connection
- [ ] Model cards showing real-time status (pending → running → step count → done)
- [ ] Expanding step trace viewer (thought → tool call → observation)
- [ ] Progress indicators and timing display
- [ ] Winner announcement when race completes

**Day 12 — Leaderboard + Research Dashboard**
- [ ] Leaderboard table with sortable columns
- [ ] Per-model detail view (score distribution, category breakdown)
- [ ] Simple charts (recharts): model comparison bar chart, score over time
- [ ] Responsive design pass

### Phase 5: Polish + Deploy (Days 13–14)

**Day 13 — Hardening**
- [ ] Input sanitization (prevent prompt injection in task submissions)
- [ ] Error handling throughout (graceful failures, user-friendly error states)
- [ ] Rate limiting for task submission (IP-based, via Redis)
- [ ] Add loading states, empty states, error states to frontend
- [ ] Write 10+ good challenge tasks across all categories

**Day 14 — Deploy + Documentation**
- [ ] Multi-stage Docker build (optimize image size)
- [ ] Write `docs/methodology.md` — how scoring works, what models are tested
- [ ] Write `docs/architecture.md` — system design overview
- [ ] README with screenshots, setup guide, architecture diagram
- [ ] Deploy to chosen platform (Railway/Render for quick start, or AWS ECS)
- [ ] Test end-to-end in production

---

## 14. Claude Code & Cursor Workflow Tips

### Recommended Workflow

```
Day-to-day development:
1. Use CURSOR for writing code in files — it's great for autocomplete,
   inline edits, and multi-file refactoring
2. Use CLAUDE CODE (terminal) for:
   - Running docker compose commands
   - Running migrations
   - Debugging failing tests
   - Complex refactors across many files
   - "Build the entire provider layer following the BaseProvider pattern"

Best practice:
- Open the project in Cursor
- Keep a terminal with Claude Code running alongside
- Use Cursor for focused file editing
- Use Claude Code for "build this whole module" type tasks
```

### Suggested Claude Code Prompts (in order)

```bash
# Day 1
"Set up a Flask app with app factory pattern, docker-compose with
Postgres and Redis, Celery integration, and a /health endpoint.
Follow the project structure in docs/architecture.md"

# Day 2
"Create SQLAlchemy models for: Task, Run, Step, Score, ModelConfig,
Challenge. Use the schema from docs/architecture.md. Set up Alembic
and create the initial migration."

# Day 3
"Implement the LLM provider layer: BaseProvider ABC, GroqProvider,
GeminiProvider, HuggingFaceProvider, OllamaProvider. Each should
implement the chat() method returning LLMResponse. Add rate limiting."

# Day 5
"Implement a ReAct agent in app/engine/agent.py that uses the provider
and tool interfaces. It should parse Thought/Action/Final Answer format
and support an on_step callback for real-time streaming."

# And so on...
```

---

## 15. Free Tier Budget Estimation

With 4 providers and their limits, your daily capacity is roughly:

| Provider | Daily Limit | Models | Runs/Day (10 steps each) |
|----------|-------------|--------|--------------------------|
| Groq | 14,400 req | 3 | ~480 per model |
| Gemini | 1,500 req | 2 | ~75 per model |
| HuggingFace | ~1,000 req | 2 | ~50 per model |
| Ollama | Unlimited | 2+ | Unlimited |

**Total: ~600–1,200 complete races per day on free tiers alone.**

That's enough for real user testing and generating meaningful research data.

---

## 16. What Makes This "Research-Grade"

1. **Reproducible methodology** documented in `/docs/methodology.md`
2. **Standardized evaluation** across all models (same tools, same prompts, same scoring)
3. **Public, transparent data** — every step of every run is visible
4. **Statistical significance** — leaderboard shows confidence intervals, not just averages
5. **Category-level analysis** — which models excel at math vs. research vs. reasoning
6. **Open source** — anyone can verify, replicate, or extend

This data doesn't exist publicly today. You'd be creating a genuinely useful benchmark.

---

## 17. Future Enhancements (Post-MVP)

- **LLM-as-Judge** scoring (use Gemini Flash to judge open-ended answers)
- **User accounts** — save history, track personal model preferences
- **Custom model configs** — let users add their own API keys for paid models
- **A/B testing** — different agent prompts/strategies per model
- **Export** — download race results as JSON/CSV for research
- **Embedding-based similarity scoring** for semantic correctness
- **Community challenges** — users submit and vote on new challenges
