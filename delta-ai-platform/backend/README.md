# Delta AI Local Backend — v0.1 foundation

This is the new local-first backend foundation. It is intentionally separate from the legacy web backend while its behaviour and data migration are validated.

## Requirements

- Python 3.11 or newer.
- The dependencies in `requirements.txt`.

## Install and run

From this directory:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m delta_platform
```

The API listens on `127.0.0.1:8765` by default. OpenAPI documentation is available at `http://127.0.0.1:8765/docs`.

## Configuration

- `DELTA_AI_DATA_DIR`: local data directory. Defaults to `~/.local/share/delta-ai`.
- `DELTA_AI_HOST`: bind address. Defaults to `127.0.0.1`; do not expose the service to a network without a security review.
- `DELTA_AI_PORT`: port. Defaults to `8765`.

## Initial endpoints

- `GET /api/v1/health`: non-sensitive local service status.
- `POST /api/v1/knowledge/search`: retrieve matching local knowledge.

The first slice provides retrieval, not generative AI. It does not call cloud APIs and does not execute shell commands. Knowledge ingestion, user authentication, the responsive PWA integration, and the Terminal Bridge are separate planned steps.

## Tests

```bash
PYTHONPATH=. python -m unittest discover -s tests -v
```

The store uses SQLite FTS5 when available and falls back to bounded parameterized LIKE queries when the SQLite build does not include FTS5.
