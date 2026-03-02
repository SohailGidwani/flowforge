# FlowForge

**Open-source Agent Model Arena** — submit a task and watch multiple LLMs race to solve it as autonomous agents in real time.

Each model enters a ReAct (Reason + Act) loop with access to tools like web search, Wikipedia, a calculator, and a Python sandbox. The platform tracks every step, scores each run on correctness, efficiency, latency, and tool accuracy, then feeds results into a public leaderboard and research dashboard.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Agent Engine](#agent-engine)
- [Scoring System](#scoring-system)
- [Adding Models](#adding-models)
- [Adding Tools](#adding-tools)
- [Running Tests](#running-tests)
- [Troubleshooting](#troubleshooting)

---

## Features

- **Multi-model races** — dispatch the same task to 5+ LLMs simultaneously via Celery workers
- **Real-time streaming** — watch agent reasoning, tool calls, and results appear live via WebSockets
- **ReAct agent engine** — Thought → Action → Observation loop with automatic tool execution
- **5 built-in tools** — web search, Wikipedia, calculator, Python executor, string manipulation
- **4 LLM providers** — Groq, Google Gemini, HuggingFace Inference API, Ollama (local)
- **Auto-scoring** — 4-dimensional scoring: correctness (40%), efficiency (25%), latency (20%), tool accuracy (15%)
- **Curated challenges** — 10 pre-built tasks across math, research, reasoning, code, and multi-step categories
- **Leaderboard** — aggregated model rankings with sortable columns
- **Research dashboard** — analytics broken down by task category
- **Rate limiting** — Redis-backed per-provider rate limiting with exponential backoff
- **Retry logic** — automatic retries with backoff on 429/5xx errors from all providers
- **Docker Compose** — full stack in one command (Flask, Celery, PostgreSQL, Redis, React/Nginx)

---

## Architecture

```
                    +-----------+
                    |  Frontend |  React + Vite + TailwindCSS
                    |  (Nginx)  |  Port 3000
                    +-----+-----+
                          |
             /api/*       |       /socket.io/
                    +-----+-----+
                    | Flask API |  Gunicorn + Eventlet
                    | + SocketIO|  Port 5001
                    +-----+-----+
                          |
                +---------+---------+
                |                   |
          +-----+-----+     +------+------+
          |   Celery   |     |    Redis    |
          |   Workers  |     |  (Broker +  |
          | (6 threads)|     |  Pub/Sub)   |
          +-----+------+     +------+------+
                |                   |
          +-----+-----+            |
          | PostgreSQL |            |
          |  (Data)    |            |
          +------------+            |
                                    |
          Worker publishes step events to Redis
          Flask subscribes and pushes to WebSocket clients
```

---

## Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- API keys for at least one provider (see [Configuration](#configuration))

### 1. Clone and configure

```bash
git clone https://github.com/yourusername/flowforge.git
cd flowforge
```

Create a `.env` file in the project root:

```env
# Flask
FLASK_APP=app
FLASK_ENV=development
SECRET_KEY=change-me-to-a-random-string

# Database
DATABASE_URL=postgresql://flowforge:flowforge_dev@db:5432/flowforge
DB_PASSWORD=flowforge_dev

# Redis
REDIS_URL=redis://redis:6379/0

# LLM Provider API Keys (add the ones you have)
GROQ_API_KEY=gsk_your_groq_key_here
GEMINI_API_KEY=your_gemini_key_here
HF_API_TOKEN=hf_your_huggingface_token_here

# Ollama (optional — for local models)
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

### 2. Start everything

```bash
docker compose up --build -d
```

This starts 6 services: Flask API, Celery worker, Celery beat, PostgreSQL, Redis, and the React frontend.

### 3. Initialize the database

```bash
docker compose exec web flask db upgrade
docker compose exec web flask seed
```

### 4. Open the app

| Service | URL |
|---------|-----|
| Frontend (UI) | [http://localhost:3000](http://localhost:3000) |
| Backend API | [http://localhost:5001/api](http://localhost:5001/api) |
| Health check | [http://localhost:5001/health](http://localhost:5001/health) |

---

## Configuration

### API Keys

FlowForge uses free-tier APIs. Get your keys here:

| Provider | Sign-up | Free Tier |
|----------|---------|-----------|
| **Groq** | [console.groq.com](https://console.groq.com) | 30 req/min, 14,400 req/day |
| **Google Gemini** | [aistudio.google.com](https://aistudio.google.com/apikey) | 15 req/min, 1,500 req/day |
| **HuggingFace** | [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) | Rate-limited |
| **Ollama** | [ollama.com](https://ollama.com) | Unlimited (local) |

You only need **one** provider to get started. Groq is recommended — it's fast and has a generous free tier.

### Default Models

| Model | Provider | Context Window |
|-------|----------|---------------|
| Llama 3.3 70B | Groq | 131K |
| Llama 3.1 8B | Groq | 131K |
| Llama 4 Scout 17B | Groq | 131K |
| Qwen3 32B | Groq | 131K |
| Gemini 2.5 Flash | Gemini | 1M |

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes | Flask secret key for sessions |
| `DATABASE_URL` | Yes | PostgreSQL connection string |
| `REDIS_URL` | Yes | Redis connection string |
| `GROQ_API_KEY` | No* | Groq API key |
| `GEMINI_API_KEY` | No* | Google Gemini API key |
| `HF_API_TOKEN` | No* | HuggingFace API token |
| `OLLAMA_BASE_URL` | No | Ollama server URL (default: `http://host.docker.internal:11434`) |

\* At least one provider key is required.

---

## Usage

### Docker Commands

```bash
# Start all services
docker compose up -d

# Stop all services (keeps data)
docker compose down

# Stop and delete all data (database volumes)
docker compose down -v

# Rebuild after code changes
docker compose up --build -d

# Rebuild a single service
docker compose up --build -d worker

# View logs
docker compose logs -f              # all services
docker compose logs -f worker       # worker only
docker compose logs --tail=50 web   # last 50 lines

# Check status
docker compose ps

# Restart a service
docker compose restart worker

# Run database migrations
docker compose exec web flask db upgrade

# Re-seed data
docker compose exec web flask seed

# Open a database shell
docker compose exec db psql -U flowforge -d flowforge
```

### Running a Race via API

```bash
# Create a race (all active models)
curl -s -X POST http://localhost:5001/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the capital of France? Look it up on Wikipedia."}' \
  | python3 -m json.tool

# Create a race with specific models (by model config ID)
curl -s -X POST http://localhost:5001/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Calculate sqrt(144) + 15 * 3", "model_config_ids": [1, 2, 5]}' \
  | python3 -m json.tool

# Run a curated challenge
curl -s -X POST http://localhost:5001/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"challenge_id": 1}' \
  | python3 -m json.tool

# Check results (replace TASK_ID)
curl -s http://localhost:5001/api/tasks/TASK_ID | python3 -m json.tool

# List available models
curl -s http://localhost:5001/api/models | python3 -m json.tool

# List challenges
curl -s http://localhost:5001/api/challenges | python3 -m json.tool

# View leaderboard
curl -s http://localhost:5001/api/leaderboard | python3 -m json.tool
```

---

## API Reference

All endpoints are prefixed with `/api`.

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/tasks` | Create a new race |
| `GET` | `/api/tasks/<task_id>` | Get task with all runs, steps, and scores |

**POST /api/tasks** body:
```json
{
  "prompt": "Your task description",
  "challenge_id": 1,
  "model_config_ids": [1, 2, 5]
}
```
All fields except `prompt` (or `challenge_id`) are optional. If `model_config_ids` is omitted, all active models participate.

### Models

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/models` | List all active model configurations |

### Challenges

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/challenges` | List all active curated challenges |

### Leaderboard

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/leaderboard` | Aggregated model scores across all completed runs |

### Research

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/research/analytics` | Analytics by task category with per-model breakdowns |

### WebSocket Events

Connect via Socket.IO at `http://localhost:5001`.

| Direction | Event | Payload | Description |
|-----------|-------|---------|-------------|
| Client -> Server | `join_race` | `{task_id}` | Subscribe to live updates for a race |
| Client -> Server | `leave_race` | `{task_id}` | Unsubscribe |
| Server -> Client | `step_update` | Step object | Real-time agent step (thought, tool call, answer) |
| Server -> Client | `run_complete` | `{run_id, model_name, status, final_answer}` | A model finished |

---

## Project Structure

```
flowforge/
├── docker-compose.yml          # Full stack orchestration
├── Dockerfile                  # Backend image (Python 3.12)
├── requirements.txt            # Python dependencies
├── .env                        # API keys and config (not committed)
│
├── app/
│   ├── __init__.py             # Flask app factory + Celery entry point
│   ├── config.py               # Configuration from env vars
│   ├── extensions.py           # DB, Redis, Celery, SocketIO init
│   ├── seeds.py                # Database seeding script
│   │
│   ├── models/                 # SQLAlchemy models
│   │   ├── task.py             # User-submitted tasks
│   │   ├── run.py              # One model's attempt at a task
│   │   ├── step.py             # Individual agent steps
│   │   ├── score.py            # Scoring results
│   │   ├── challenge.py        # Curated challenge tasks
│   │   └── model_config.py     # Model registry
│   │
│   ├── api/                    # REST endpoints
│   │   ├── tasks.py            # POST + GET tasks
│   │   ├── challenges.py       # GET challenges
│   │   ├── models_api.py       # GET models
│   │   ├── leaderboard.py      # GET leaderboard
│   │   └── research.py         # GET analytics
│   │
│   ├── websocket/
│   │   └── race.py             # Socket.IO + Redis Pub/Sub bridge
│   │
│   ├── engine/
│   │   ├── agent.py            # ReAct agent executor
│   │   ├── prompts.py          # System prompt template
│   │   ├── scoring.py          # Auto-scoring engine
│   │   │
│   │   ├── providers/          # LLM provider integrations
│   │   │   ├── base.py         # BaseProvider ABC + retry logic
│   │   │   ├── groq.py         # Groq (OpenAI-compatible)
│   │   │   ├── gemini.py       # Google Gemini
│   │   │   ├── huggingface.py  # HuggingFace Inference API
│   │   │   ├── ollama.py       # Local Ollama
│   │   │   └── __init__.py     # Provider factory + rate limiter wrapper
│   │   │
│   │   └── tools/              # Agent tools
│   │       ├── base.py         # BaseTool ABC
│   │       ├── calculator.py   # Math evaluation (AST-based)
│   │       ├── web_search.py   # DuckDuckGo search
│   │       ├── wikipedia_tool.py # Wikipedia lookup
│   │       ├── python_exec.py  # Sandboxed Python execution
│   │       └── string_tools.py # String operations
│   │
│   ├── workers/                # Celery tasks
│   │   ├── run_agent.py        # Execute single model run
│   │   └── race.py             # Orchestrate parallel race
│   │
│   └── utils/
│       ├── rate_limiter.py     # Redis-backed rate limiting
│       ├── sanitizer.py        # Input sanitization
│       └── token_counter.py    # Token counting utilities
│
├── frontend/                   # React SPA
│   ├── Dockerfile              # Node build + Nginx serve
│   ├── nginx.conf              # Reverse proxy to API + WebSocket
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── src/
│       ├── App.jsx             # Router + layout
│       ├── pages/
│       │   ├── Home.jsx        # Task submission + challenge picker
│       │   ├── Race.jsx        # Live race dashboard
│       │   ├── Leaderboard.jsx # Model rankings + charts
│       │   └── Research.jsx    # Analytics dashboard
│       ├── components/
│       │   ├── TaskForm.jsx    # Task input + model selector
│       │   ├── ModelCard.jsx   # Individual model run card
│       │   ├── RaceTrack.jsx   # Race progress bars
│       │   ├── StepTrace.jsx   # Agent step viewer
│       │   └── ScoreChart.jsx  # Bar + radar charts
│       └── hooks/
│           └── useSocket.js    # WebSocket connection hook
│
├── seeds/
│   ├── models.json             # Default model configurations
│   └── challenges.json         # Curated challenge tasks
│
├── migrations/                 # Alembic database migrations
├── tests/                      # Pytest test suite
└── docs/
    └── flowforge-architecture.md
```

---

## Agent Engine

Each model run goes through a **ReAct (Reason + Act)** loop:

```
User Task
    │
    ▼
┌─────────────────────────┐
│  LLM generates response │◄──────────────────┐
└──────────┬──────────────┘                    │
           │                                   │
     ┌─────┴─────┐                             │
     │  Parse    │                             │
     │  response  │                             │
     └─────┬─────┘                             │
           │                                   │
    ┌──────┴──────┐                            │
    │             │                            │
 Tool Call    Final Answer                     │
    │             │                            │
    ▼             ▼                            │
┌────────┐   Return result                    │
│Execute │                                    │
│ tool   │                                    │
└───┬────┘                                    │
    │                                         │
    ▼                                         │
 Observation ─── append to messages ──────────┘
```

**System Prompt:**
```
You are a helpful assistant that solves tasks step by step.

You have access to these tools:
- calculator: Evaluate math expressions. Input: expression string
- web_search: Search the web for current information. Input: search query
- wikipedia: Look up a Wikipedia article. Input: article topic/title
- python_exec: Execute Python code. Input: Python code string
- string_tools: String manipulation. Input: operation|text

To use a tool, respond in EXACTLY this format:
Thought: <your reasoning>
Action: <tool_name>
Action Input: <input to the tool>

When you have the final answer:
Thought: <your final reasoning>
Final Answer: <your answer>
```

**Max steps per run:** 10
**Timeout:** 120 seconds (soft), 150 seconds (hard)

---

## Scoring System

Each completed run is automatically scored on 4 dimensions:

| Dimension | Weight | Calculation |
|-----------|--------|-------------|
| **Correctness** | 40% | `exact` match, `contains` substring, or `0.5` for open-ended |
| **Efficiency** | 25% | Fewer steps + fewer tokens = higher score |
| **Latency** | 20% | Log-scaled: 1s = 0.67, 10s = 0.33, 100s = 0.0 |
| **Tool Accuracy** | 15% | Percentage of tool calls that returned useful results |

**Overall Score** = `0.40 * correctness + 0.25 * efficiency + 0.20 * latency + 0.15 * tool_accuracy`

Scores range from 0.0 to 1.0. For curated challenges with expected answers, correctness is auto-evaluated. For free-form tasks, correctness defaults to 0.5.

---

## Adding Models

### Via Database

```bash
docker compose exec db psql -U flowforge -d flowforge -c "
INSERT INTO model_configs (name, provider, model_id, is_active, context_window)
VALUES ('My Model Name', 'groq', 'model-id-from-provider', true, 131072);
"
```

### Via Seed File

Add to `seeds/models.json`:
```json
{
  "name": "My Model Name",
  "provider": "groq",
  "model_id": "model-id-from-provider",
  "context_window": 131072
}
```

Then re-seed: `docker compose exec web flask seed`

**Supported provider values:** `groq`, `gemini`, `huggingface`, `ollama`

### Using Ollama (Local Models)

1. Install [Ollama](https://ollama.com) and pull a model:
   ```bash
   ollama pull llama3.1:8b
   ```

2. Add to database with provider `ollama` and the model tag as `model_id`:
   ```bash
   docker compose exec db psql -U flowforge -d flowforge -c "
   INSERT INTO model_configs (name, provider, model_id, is_active, context_window)
   VALUES ('Llama 3.1 8B (Local)', 'ollama', 'llama3.1:8b', true, 131072);
   "
   ```

3. Ensure `OLLAMA_BASE_URL` is set in `.env` (Docker uses `http://host.docker.internal:11434`).

---

## Adding Tools

1. Create a new file in `app/engine/tools/`:

```python
from app.engine.tools.base import BaseTool

class MyTool(BaseTool):
    name = "my_tool"
    description = "What this tool does. Input: what the input should be"

    def execute(self, input_str: str) -> str:
        # Your logic here
        return "result string"
```

2. Register it in `app/engine/tools/__init__.py`:

```python
from app.engine.tools.my_tool import MyTool

def get_all_tools():
    return [
        CalculatorTool(),
        WebSearchTool(),
        WikipediaTool(),
        PythonExecTool(),
        StringTool(),
        MyTool(),  # Add here
    ]
```

3. Rebuild: `docker compose up --build -d worker`

The agent will automatically have access to the new tool in its system prompt.

---

## Running Tests

```bash
# Install dependencies locally
pip install -r requirements.txt

# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_agent.py -v

# Run with coverage
python -m pytest tests/ --cov=app --cov-report=term-missing
```

**Test suite covers:**
- Agent parser (ReAct format, mixed outputs, edge cases)
- API endpoints (tasks, models, challenges, leaderboard, research)
- Provider base classes
- Scoring engine
- All 5 tools (calculator, string, python exec)

---

## Troubleshooting

### Docker daemon not running
```
Cannot connect to the Docker daemon
```
Start Docker Desktop or the Docker daemon service.

### Port already in use
```
Bind for 0.0.0.0:5001 failed: port is already allocated
```
Change the port mapping in `docker-compose.yml` (e.g., `5002:5000`).

### Celery worker not processing tasks
Check that the worker started and connected to Redis:
```bash
docker compose logs worker --tail=20
```
Look for `celery@... ready.` in the output.

### Models failing with 429 errors
Your API key has hit the provider's rate limit. The system retries 3 times with exponential backoff. If it still fails, wait a few minutes or reduce the number of simultaneous models in a race.

### Web search returning "rate limited"
DuckDuckGo rate limits heavy usage. The tool retries automatically. If persistent, reduce race concurrency or add delays between races.

### Database connection errors
```bash
# Check if PostgreSQL is running
docker compose ps db

# Reset database completely
docker compose down -v
docker compose up -d
docker compose exec web flask db upgrade
docker compose exec web flask seed
```

### Rebuilding from scratch
```bash
docker compose down -v          # Stop and remove volumes
docker compose up --build -d    # Rebuild everything
docker compose exec web flask db upgrade
docker compose exec web flask seed
```
