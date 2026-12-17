# Network Route Optimization API

A modular, production-ready Flask REST API for managing directed network topologies (nodes and latency-weighted edges), computing minimum-latency routes using Dijkstra's algorithm, and querying persisted route lookup history.

## Architecture

```mermaid
flowchart TD
    Client["HTTP Client / Swagger UI (/docs)"] --> Routes["Routes Layer (app/routes)"]
    Routes --> Schemas["Validation & Serialization (app/schemas)"]
    Routes --> Services["Service Layer (app/services)"]
    Services --> Dijkstra["Decoupled Dijkstra Engine (routing_service.py)"]
    Services --> Repos["Repository Layer (app/repositories)"]
    Repos --> Models["SQLAlchemy 2.x Models (app/models)"]
    Models --> DB["MySQL (Production/Docker) or SQLite (Local/Tests)"]
```

### Layered Design
- `app/routes/` — Flask-Smorest blueprints defining HTTP endpoints and OpenAPI contracts.
- `app/schemas/` — Strict Marshmallow input validation (rejecting booleans/strings for numeric latency, self-loops, blank names) and response serialization.
- `app/services/` — Business rules and the pure, framework-agnostic Dijkstra engine (`app/services/routing_service.py`).
- `app/repositories/` — Encapsulated SQLAlchemy 2.x data-access queries.
- `app/models/` — Relational schema with indexes, unique constraints, and cascade deletes.
- `app/utils/` — Uniform JSON error handling, domain exceptions, and UTC ISO-8601 datetime helpers.

## Tech Stack & Design Decisions

| Area | Choice | Rationale |
| --- | --- | --- |
| Web Framework | Flask 3 + Application Factory | Lightweight, testable per-environment configuration (`development`, `testing`, `production`). |
| Validation & Docs | Marshmallow + Flask-Smorest | Enforces strict input types with `400 Bad Request` errors and auto-generates OpenAPI 3.0 + Swagger UI at `/docs`. |
| Shortest Path | `heapq` Dijkstra (`O((V + E) log V)`) | Optimal for non-negative edge latencies; decoupled from Flask/SQLAlchemy for isolated unit testing. |
| Float Precision | `decimal.Decimal` accumulation | Prevents binary float drift (e.g., `12.5 + 10.9` returns `23.4`, not `23.400000000000002`). |
| Graph Model | Directed edges (`source -> destination`) | Asymmetric network links are common in routing; reverse links can be added explicitly if bidirectional. |
| Database | SQLAlchemy 2.x (`MySQL` / `SQLite`) | Uses `DATABASE_URL` (`mysql+pymysql://...`) in Docker/production and falls back to `sqlite:///network_routes.db` locally (`sqlite:///:memory:` in tests). |
| DB Integrity | Indexes + `ON DELETE CASCADE` | Indexed `nodes.name`, `edges` FKs, and `route_history` filter columns (`source`, `destination`, `created_at`). SQLite enables `PRAGMA foreign_keys=ON` on connect. |

## Local Setup & Running the Server

1. **Create and activate a virtual environment (Python 3.11+):**
   ```bash
   python -m venv .venv
   # Linux/macOS:
   source .venv/bin/activate
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements-dev.txt
   ```

3. **Optional environment configuration:**
   ```bash
   cp .env.example .env
   ```
   Without `DATABASE_URL`, the app automatically uses local SQLite (`sqlite:///network_routes.db`).

4. **Start the server:**
   ```bash
   python wsgi.py
   ```
   The API listens on `http://localhost:5000` and serves Swagger UI at `http://localhost:5000/docs`.

## Running with Docker Compose (MySQL)

```bash
docker compose up --build
```
This starts:
- `db`: MySQL 8.0 with healthcheck on port `3306`
- `api`: Gunicorn WSGI server on port `5000` connected to MySQL via `DATABASE_URL`

## Running Tests & Linting

Run the unit and integration test suite with branch coverage:
```bash
pytest --cov=app --cov-report=term-missing
```

Run Ruff lint and format checks:
```bash
ruff check .
ruff format --check .
```

## API Reference

Interactive Swagger UI is available at **[http://localhost:5000/docs](http://localhost:5000/docs)** (OpenAPI JSON at `/openapi.json`).

### 1. Health Check — `GET /health`
```bash
curl http://localhost:5000/health
```
Response (`200 OK`):
```json
{"status": "ok"}
```

### 2. Add Node — `POST /nodes`
```bash
curl -X POST http://localhost:5000/nodes \
  -H "Content-Type: application/json" \
  -d '{"name": "ServerA"}'
```
Response (`201 Created`):
```json
{"id": 1, "name": "ServerA"}
```

### 3. List Nodes — `GET /nodes`
```bash
curl http://localhost:5000/nodes
```

### 4. Delete Node — `DELETE /nodes/{id}`
Deletes the node and cascades removal of all connected incoming/outgoing edges (`404` if missing).
```bash
curl -X DELETE http://localhost:5000/nodes/1
```

### 5. Add Directed Edge — `POST /edges`
```bash
curl -X POST http://localhost:5000/edges \
  -H "Content-Type: application/json" \
  -d '{"source": "ServerA", "destination": "ServerB", "latency": 12.5}'
```
Response (`201 Created`):
```json
{"id": 1, "source": "ServerA", "destination": "ServerB", "latency": 12.5}
```

### 6. List Edges — `GET /edges`
```bash
curl http://localhost:5000/edges
```

### 7. Delete Edge — `DELETE /edges/{id}`
```bash
curl -X DELETE http://localhost:5000/edges/1
```

### 8. Find Shortest Route — `POST /routes/shortest`
```bash
curl -X POST http://localhost:5000/routes/shortest \
  -H "Content-Type: application/json" \
  -d '{"source": "ServerA", "destination": "ServerD"}'
```
Response (`200 OK`):
```json
{"total_latency": 23.4, "path": ["ServerA", "ServerB", "ServerD"]}
```
When no directed path exists (`404 Not Found`):
```json
{"error": "No path exists between ServerA and ServerD"}
```

### 9. Get Route Query History — `GET /routes/history`
Supports optional query params: `source`, `destination`, `limit` (positive integer), `date_from`, and `date_to` (inclusive ISO-8601 UTC/offset timestamps).
```bash
curl "http://localhost:5000/routes/history?source=ServerA&limit=10&date_from=2026-02-20T00:00:00Z"
```
Response (`200 OK`):
```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerD",
    "total_latency": 23.4,
    "path": ["ServerA", "ServerB", "ServerD"],
    "created_at": "2026-02-20T14:32:00Z"
  }
]
```
