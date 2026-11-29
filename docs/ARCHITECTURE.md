# Delta AI — Target Architecture

## Overview

The first application is a responsive PWA backed by a local-first Python service. The same backend API can later be used by native mobile and desktop clients.

```text
Mobile browser / Desktop browser / installed PWA
                    |
              HTTPS or localhost
                    |
              Application API
                    |
       +------------+-------------+
       |            |             |
   Chat service  Knowledge     Device API
       |          service          |
   Orchestrator     |         Permission gate
       |        SQLite/FTS5         |
   Language       Local data   Delta Terminal Bridge
   interface                    (separate process)
       |
  Rule-based / retrieval now
  Local language model later
```

## Components

### 1. Client application

The first standalone client is implemented in `delta-ai-platform/frontend` as a responsive React PWA. The local backend serves its production build from `frontend/dist` when present. The older `delta-ai-web` client remains preserved during migration.

- Responsive React PWA, with accessible mobile and desktop layouts.
- Arabic/English interface and right-to-left support.
- Communicates only with documented API contracts.
- Does not contain secrets or direct operating-system privileges.
- May later be wrapped by Android or desktop shells without moving business logic into the client.

### 2. Application API

- Python and FastAPI initially.
- Versioned routes under `/api/v1`.
- Input validation, authentication boundaries, request limits, and structured errors.
- Health and readiness endpoints must not reveal secrets or private paths.
- Local deployment binds to loopback by default. Network exposure requires deliberate configuration and security review.

### 3. Domain services

Keep separate services for:
- Chat orchestration and conversation state.
- Cybersecurity knowledge retrieval.
- Source ingestion and document processing.
- Security policy and scope decisions.
- Language-engine interface.
- Device/terminal integration interface.

API route handlers should remain thin and must not implement database or shell policy directly.

### 4. Storage

SQLite is the first supported local database. Use explicit schema migrations and transactions. SQLite FTS5 is the initial text-search implementation. Storage interfaces should allow a future database backend without changing domain services.

Existing databases in the legacy application are preserved. No automatic destructive migration is permitted. Import/export and migration tooling must be separately tested against copies before touching existing data.

### 5. Language engine

Define a provider-neutral interface. The first release may use deterministic routing, curated knowledge retrieval, templates, and transparent fallback responses. A locally trained language model is a later research track; no pretrained weights or cloud inference are silently introduced.

Every response path should identify whether its answer came from local knowledge, a deterministic rule, or a model.

### 6. Delta Terminal Bridge

The bridge is a separate local process installed in Termux. It exposes a narrowly scoped local API and communicates with the application through an authenticated loopback connection. It selects a Termux or Ubuntu proot runner explicitly; paths and executables must never be assumed to be shared.

The bridge is not part of the web server's process and does not grant the web application unrestricted shell access. See [EXECUTION_SECURITY.md](EXECUTION_SECURITY.md).

## Portability and deployment

- Development: local backend plus local frontend dev server.
- Single-device use: backend and database on the same computer/phone; browser connects to loopback.
- LAN use: optional, disabled by default, with authentication and explicit network configuration.
- Hosted deployment: optional future distribution mode. It must not be required for the local product and must not silently move private knowledge or terminal access to a server.

## Architecture rules

1. No cloud-specific SDK imports inside domain services.
2. No direct SQL in API route handlers.
3. No shell invocation from the chat API.
4. No credentials in source control or frontend bundles.
5. No destructive database changes without a versioned migration and backup/restore test.
6. External integrations must be optional adapters with safe disabled defaults.
