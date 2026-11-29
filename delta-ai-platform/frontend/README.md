# Delta AI PWA — v0.1

Responsive, installable Progressive Web App for the local-first Delta AI backend.

## Run locally

Terminal 1 — backend:

```bash
cd delta-ai-platform/backend
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m delta_platform
```

Terminal 2 — frontend development server:

```bash
cd delta-ai-platform/frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`. Vite forwards `/api` requests to the local backend on port 8765.

## Production build

```bash
cd delta-ai-platform/frontend
npm install
npm run build
cd ../backend
PYTHONPATH=. python -m delta_platform
```

The backend serves `frontend/dist` automatically when the build exists. Open `http://127.0.0.1:8765`.

## PWA and offline behaviour

The service worker caches only the static application shell and same-origin build assets. All `/api/` requests are network-only and are never cached, so chat content and knowledge responses are not placed in the service-worker cache. Installability depends on browser support and a secure context (localhost or HTTPS).

## Honest capability boundary

The chat endpoint retrieves matching local knowledge and returns source material. It does not generate a free-form answer using a language model. The local language engine is a separate future milestone.
