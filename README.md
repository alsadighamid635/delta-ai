# Delta AI

**Delta AI is an independent, local-first cybersecurity workspace.** The first release is a responsive Progressive Web App for phones, tablets, laptops, and desktop browsers, backed by a local Python API and SQLite knowledge store.

## Current release: v0.1 foundation

- Responsive React PWA with Arabic/English interface and RTL/LTR layouts.
- Installable app shell where the browser supports PWA installation.
- Local FastAPI service and SQLite knowledge database.
- Local full-text knowledge retrieval (SQLite FTS5, with a fallback).
- Bundled starter cybersecurity notes covering the CIA triad, SQL injection prevention, password storage, authorized Nmap use, and patch management.
- Service worker caches static app resources only. API responses, conversations, and knowledge results are not cached by the service worker.
- The current chat is transparent local retrieval. **A generative language model has not yet been connected or trained.**

## Quick start

### 1. Start the local backend

```bash
cd delta-ai-platform/backend
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m delta_platform
```

The API listens on `127.0.0.1:8765`. The default data directory is `~/.local/share/delta-ai`. You can override it with `DELTA_AI_DATA_DIR`.

### 2. Build the PWA

In another terminal:

```bash
cd delta-ai-platform/frontend
npm install
npm run build
```

Restart the backend after building. It automatically serves `delta-ai-platform/frontend/dist` when that directory exists. Open:

```text
http://127.0.0.1:8765
```

For frontend development, run `npm run dev` in the frontend directory. Vite serves port 5173 and proxies API calls to the backend at port 8765.

## Device support

- **Phones:** responsive narrow layout, touch-sized controls, safe-area spacing, and a slide-out navigation drawer.
- **Tablets:** adaptive content width and navigation.
- **Laptops/desktops:** persistent sidebar and centered workspace with wide-screen constraints.
- **Installable PWA:** use the browser's install action on localhost or HTTPS when supported.

The UI is designed for these screen classes. Physical device/browser testing remains necessary before claiming certification across all devices.

## Local-first architecture

```text
Phone / Tablet / Laptop browser (PWA)
                 |
          Local FastAPI API
                 |
       Chat + Knowledge services
                 |
           SQLite / FTS5

Future integration:
Delta Terminal Bridge (separate local process)
Termux runner / Ubuntu proot runner
Local language model (research track)
```

See:
- [Product vision](docs/PRODUCT_VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Execution security](docs/EXECUTION_SECURITY.md)
- [Roadmap](docs/ROADMAP.md)
- [PWA setup and limitations](delta-ai-platform/frontend/README.md)

## Project areas

- `delta-ai-platform/backend`: new local-first API and SQLite core.
- `delta-ai-platform/frontend`: new responsive PWA.
- `delta-ai/`: existing local CLI engine, preserved during migration.
- `delta-ai-web/`: legacy web application, preserved for compatibility and data migration planning.

No existing databases or legacy application data are removed by the v0.1 foundation.

## Security and limitations

- The backend binds to loopback (`127.0.0.1`) by default.
- Do not expose it to a LAN or the public internet without adding and reviewing authentication, origin controls, and transport security.
- The PWA service worker does not cache API requests.
- The current version does not execute terminal commands.
- Terminal integration will be implemented as a separate, authenticated, allowlisted bridge with explicit approval for system changes.
- proot is not a complete security sandbox.
- The local language model is not yet available; no hosted LLM or pretrained weights are silently used.

## Development checks

GitHub Actions runs:
- Python backend unit tests.
- Production build of the responsive PWA.

A passing CI build does not replace testing on physical phones, tablets, and desktop browsers.
