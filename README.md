skill_sync_ai
=============

MVP: a web app where users enter a problem and receive a structured answer compiled from Slack, Confluence, Jira, GitHub, and the public web. This scaffold includes:
- Backend: FastAPI (Python 3.11+), modular LLM (Gemini default), connector stubs, search orchestrator
- Frontend: React + TypeScript + Vite, React Query, basic Search page UI

Quick start
-----------

Prereqs:
- Python 3.11+
- Node.js 18+ (or 20+)
- Optional: `pnpm` (else use npm/yarn)

1) Backend
```
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env        # add keys as needed
uvicorn app.main:app --reload --port 8000
```

2) Frontend
```
cd frontend
cp .env.example .env
pnpm install                 # or npm install / yarn
pnpm dev                     # or npm run dev
```

Open the app at `http://localhost:5173`. The backend runs at `http://localhost:8000`.

Environment variables
---------------------

Backend (`backend/.env`):
- PORT=8000
- ALLOWED_ORIGINS=http://localhost:5173
- LLM_PROVIDER=gemini
- GEMINI_API_KEY=
- GEMINI_MODEL_ID=gemini-2.5-flash
- SLACK_BOT_TOKEN=
- ATLASSIAN_EMAIL=
- ATLASSIAN_API_TOKEN=
- ATLASSIAN_CONFLUENCE_BASE_URL=
- ATLASSIAN_JIRA_BASE_URL=
- GITHUB_TOKEN=
- WEB_SEARCH_PROVIDER=tavily
- TAVILY_API_KEY=
- ENABLE_REDIS=false
- REDIS_URL=redis://localhost:6379
- REQUEST_TIMEOUT_MS=10000

Frontend (`frontend/.env`):
- VITE_API_BASE_URL=http://localhost:8000

What works now
--------------
- `GET /healthz` → `{ "status": "ok" }`
- `POST /api/search` → Returns structured JSON with a placeholder solution and empty sections when no keys are configured. LLM provider and connectors are modular and ready to be wired with real credentials.
- Frontend Search page calls backend and renders sections, loading, and error states.

Next steps
----------
- Add real credentials to call Slack/Confluence/Jira/GitHub/Web providers.
- Enable Gemini by setting `GEMINI_API_KEY` (and adjust `GEMINI_MODEL_ID` if desired).
- Improve ranking heuristics and expert identification.

Dev tips
--------
- Update `ALLOWED_ORIGINS` if you change the frontend port.
- For stricter JSON from the LLM, see `app/services/search_orchestrator.py` and `app/services/llm/gemini.py`.


