# WikiPulse - Live Wikipedia Edits Dashboard

A real-time dashboard that monitors Wikipedia edits as they happen, shows trending pages, and uses AI to summarize trends and detect potential vandalism.

Repository: https://github.com/JanAli-socool/Wiki_Pulse

## Architecture

**Hexagonal Architecture (Ports & Adapters) + Vertical Slice Architecture**

```
External Systems → Adapters → Domain Core (Vertical Slices) → Adapters → External Systems
```

### Vertical Slices
1. **Edit Slice** (Write Path): Stream ingestion → Validation → Enrichment → Vandalism detection → Stats update → Broadcast
2. **Stats Slice** (Read Path): Rolling time windows (1min edits/min, 5min top pages) → WebSocket push / REST queries
3. **AI Slice** (Async): Pulse summary generation (on-demand) + Vandalism classification (heuristics + LLM fallback)

### Key Design Decisions
- **In-memory stats** with thread-safe deque buckets: Simple for MVP, swap to Redis via `StatsPort` later
- **Hybrid vandalism detection**: Heuristics first (fast, free) → LLM fallback for ambiguous cases (cost control)
- **OpenAI gpt-4o-mini**: Cheap, fast, supports JSON mode for structured output
- **Vite + React + TS + Tailwind + Zustand**: Minimal config, fast HMR, lightweight state
- **WebSocket broadcast**: Direct client push, no Redis pub/sub needed for demo scale (<10 users)
- **Starter evolution**: The provided `starter/LiveFeed.tsx` and `starter/stream_client.py` established the WebSocket feed and stream-ingestion behavior. Those flows were evolved into typed components, ports/adapters, reconnection, rolling stats, and AI enrichment rather than left as a single-file prototype.

## Quick Start

### Prerequisites
- Docker & Docker Compose for the container path
- Python 3.11+ and Node.js 20+ for local development
- OpenAI API key (for AI features)

### Running with Docker Compose

Docker Desktop with Compose v2 is the only prerequisite. Python and Node.js are not required on the host.

```bash
# macOS/Linux: copy the environment template
cp .env.example .env

# Windows PowerShell
# Copy-Item .env.example .env

# Edit .env and add your OPENAI_API_KEY
# OPENAI_API_KEY=sk-your-key-here

# Build and start both services
docker compose up --build
```

Open http://localhost:3000. The frontend is served by Nginx and proxies `/api` and `/ws` to the backend, so no frontend API URL configuration is needed.

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Health check: http://localhost:8000/health
- WebSocket: ws://localhost:8000/ws

The dashboard works without an API key; AI pulse and LLM vandalism checks require one. Stop everything with `docker compose down`.

### Running Locally (Development)

**Backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
uvicorn main:app --app-dir src --reload
```

The backend reads the repository-root `.env` when it exists. Copy `.env.example` to `.env` and set `OPENAI_API_KEY` before starting it.

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check + connected client count |
| `/ws` | WS | Real-time edit stream + stats updates |
| `/stats/edits-per-minute` | GET | Edits per minute for last N minutes |
| `/stats/top-pages` | GET | Top N most-edited pages in time window |
| `/ai/pulse` | GET | AI-generated trend summary |

## WebSocket Messages

**Edit Event:**
```json
{
  "type": "edit",
  "data": {
    "id": 123,
    "type": "edit",
    "title": "Page Title",
    "wiki": "enwiki",
    "user": "EditorName",
    "is_bot": false,
    "comment": "Edit summary",
    "timestamp": "2024-01-01T00:00:00Z",
    "vandalism": { "verdict": "clean", "confidence": 0.9, "reason": "...", "heuristic_flags": [] },
    "length_delta": 50
  }
}
```

**Stats Update:**
```json
{
  "type": "stats",
  "data": {
    "edits_per_minute": [[timestamp, count], ...],
    "top_pages": [["Title", "wiki", count], ...],
    "timestamp": "2024-01-01T00:00:00Z"
  }
}
```

## Testing

**Backend:**
```bash
cd backend
pytest -v
```

**Frontend:**
```bash
cd frontend
npm test
```

**End-to-end (Playwright):**
```bash
cd e2e
npm install
npm test
```

The E2E suite starts an isolated backend, frontend, and local SSE stream that loops through `sample_events.jsonl`. It uses an installed Chrome channel by default; set `PLAYWRIGHT_CHANNEL=msedge` to use Edge or `PLAYWRIGHT_CHANNEL=chromium` after installing Playwright's bundled Chromium.

Playwright was chosen over Selenium/C# because the dashboard is already a TypeScript/Vite application, the test needs real browser WebSocket frames, and Playwright provides isolated `webServer` startup, network-frame capture, and auto-waiting assertions without test sleeps.

## Project Structure

```
WikiPulse/
├── backend/
│   ├── src/
│   │   ├── config.py          # Pydantic settings
│   │   ├── main.py            # FastAPI app + lifespan
│   │   ├── domain/            # Core domain models
│   │   │   ├── models.py      # EditEvent, VandalismVerdict, etc.
│   │   │   └── vandalism_heuristics.py  # Rule-based detection
│   │   ├── ports/             # Port interfaces (protocols)
│   │   ├── adapters/          # Adapter implementations
│   │   │   ├── stream_adapter.py   # SSE client
│   │   │   ├── llm_adapter.py      # OpenAI client
│   │   │   └── ws_adapter.py       # WebSocket manager
│   │   ├── services/          # Use cases / application services
│   │   │   ├── stats_engine.py     # Rolling window stats
│   │   │   ├── vandalism_service.py # Hybrid detection
│   │   │   ├── edit_service.py     # Ingestion pipeline
│   │   │   └── pulse_service.py    # Trend summary
│   │   └── api/               # REST + WS endpoints
│   └── tests/                 # Unit tests
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── hooks/             # Custom hooks
│   │   ├── store/             # Zustand store
│   │   ├── api/               # API client + WS
│   │   └── types/             # TypeScript types
│   └── tests/                 # Component tests
├── e2e/
│   ├── tests/                 # Playwright integration tests
│   └── mock-stream-server.mjs # Deterministic local SSE fixture
├── docker-compose.yml
└── .env.example
```

## Assumptions & Limitations

1. **Demo scale only**: In-memory stats, single backend instance, no Redis
2. **No authentication**: Public dashboard, no user accounts
3. **English-centric heuristics**: Profanity list is English-only
4. **OpenAI dependency**: AI features require valid API key with credits
5. **Wikimedia stream reliability**: No SLA on public stream; reconnection with backoff implemented

## Future Work

- [ ] Redis for distributed stats + pub/sub for horizontal scaling
- [ ] Go-based stream ingestion service for higher throughput
- [ ] Kubernetes deployment with HPA
- [ ] User authentication + personalized watchlists
- [ ] Historical data persistence (PostgreSQL/TimescaleDB)
- [ ] Multi-language vandalism heuristics
- [x] End-to-end tests with Playwright
- [ ] Prometheus metrics + Grafana dashboards
- [ ] Rate limiting + circuit breakers for LLM calls

## License

MIT License - Assessment project