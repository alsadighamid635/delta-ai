# Delta-Security — Cybersecurity AI Assistant

A bilingual (Arabic/English) cybersecurity AI assistant using a RAG (Retrieval-Augmented Generation) architecture. Provides context-aware answers on penetration testing, malware analysis, and information security, with a strict "cybersecurity-only" scope guard.

## Project structure

```
delta-ai-web/
  backend/    FastAPI server, RAG pipeline, scrapers (port 8000)
  frontend/   React 18 + Vite UI (port 5173)
delta-ai-engine/        Terminal/CLI version of the assistant
```

## How to run

Two workflows must both be running:

| Workflow | Command | Port |
|---|---|---|
| Backend (FastAPI) | `cd delta-ai-web/backend && python main.py` | 8000 |
| Frontend (Vite) | `cd delta-ai-web/frontend && npm run dev` | 5173 |

The frontend proxies API calls to the backend. Open the app on port **5173**.

## Required secrets

All set as Replit Secrets:

| Secret | Purpose |
|---|---|
| `SESSION_SECRET` | JWT signing key |
| `GROQ_API_KEY` | Groq LLM (llama-3.3-70b-versatile) |
| `QDRANT_URL` | Qdrant Cloud cluster URL |
| `QDRANT_API_KEY` | Qdrant Cloud API key |

## Tech stack

- **Backend:** Python 3.11, FastAPI, Uvicorn, APScheduler
- **Frontend:** React 18, Vite, react-markdown
- **LLM:** Groq (`llama-3.3-70b-versatile`)
- **Vector DB:** Qdrant Cloud with `all-MiniLM-L6-v2` embeddings (fastembed/ONNX)
- **Auth:** JWT (30-day tokens), bcrypt passwords, PostgreSQL session storage
- **Auto-learning:** RSS scraper runs every 6 h (Hacker News, Krebs, SANS, SecurityWeek, NVD, BleepingComputer)

## Admin

Default admin username: `249shadow` (override with `ADMIN_USERNAME` secret). Admin endpoints are at `/api/admin/`.

## Production deployment

| Service | Platform | URL |
|---|---|---|
| Frontend | Vercel | https://frontend-livid-three-77.vercel.app |
| Backend | Render | https://cj-ww1u.onrender.com |

- `VITE_API_URL` is set on Vercel pointing to the Render backend
- The backend needs its configured environment variables in Render: `SESSION_SECRET`, `DATABASE_URL`, `GROQ_API_KEY`, and `QDRANT_URL` (plus `QDRANT_API_KEY` for authenticated Qdrant clusters).
- Frontend uses `yarn` as package manager on Vercel (npm has a bug on Vercel's build environment)
- Auto-deploy on both platforms triggers from pushes to the `main` branch on GitHub

## User preferences
