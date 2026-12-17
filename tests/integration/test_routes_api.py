"""Integration tests for /routes/shortest, /routes/history, /health, and /docs."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app.extensions import db
from app.models.route_history import RouteHistory


def _build_sample_network(client: FlaskClient) -> None:
    for name in ("ServerA", "ServerB", "ServerC", "ServerD", "ServerE"):
        assert client.post("/nodes", json={"name": name}).status_code == 201
    edges = [
        ("ServerA", "ServerB", 12.5),
        ("ServerB", "ServerD", 10.9),
        ("ServerA", "ServerD", 50.0),
        ("ServerA", "ServerC", 5.0),
        ("ServerC", "ServerD", 25.0),
    ]
    for source, destination, latency in edges:
        resp = client.post(
            "/edges",
            json={"source": source, "destination": destination, "latency": latency},
        )
        assert resp.status_code == 201


def test_shortest_route_success_and_persists_history(client: FlaskClient) -> None:
    """POST /routes/shortest returns shortest path, avoids float drift, and saves history."""
    _build_sample_network(client)

    resp = client.post(
        "/routes/shortest",
        json={"source": "ServerA", "destination": "ServerD"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data == {
        "total_latency": 23.4,
        "path": ["ServerA", "ServerB", "ServerD"],
    }
    assert str(data["total_latency"]) == "23.4"

    history_resp = client.get("/routes/history")
    assert history_resp.status_code == 200
    history = history_resp.get_json()
    assert len(history) == 1
    entry = history[0]
    assert entry["id"] == 1
    assert entry["source"] == "ServerA"
    assert entry["destination"] == "ServerD"
    assert entry["total_latency"] == 23.4
    assert entry["path"] == ["ServerA", "ServerB", "ServerD"]
    assert entry["created_at"].endswith("Z")
    # Verify ISO-8601 UTC string parses cleanly
    datetime.fromisoformat(entry["created_at"].replace("Z", "+00:00"))


def test_shortest_route_picks_lowest_latency_over_fewest_hops(client: FlaskClient) -> None:
    """Selects multi-hop path with lower latency rather than direct higher-latency edge."""
    for name in ("A", "B", "C", "D"):
        client.post("/nodes", json={"name": name})
    client.post("/edges", json={"source": "A", "destination": "D", "latency": 40.0})
    client.post("/edges", json={"source": "A", "destination": "B", "latency": 10.0})
    client.post("/edges", json={"source": "B", "destination": "C", "latency": 10.0})
    client.post("/edges", json={"source": "C", "destination": "D", "latency": 5.0})

    resp = client.post("/routes/shortest", json={"source": "A", "destination": "D"})
    assert resp.status_code == 200
    assert resp.get_json() == {
        "total_latency": 25.0,
        "path": ["A", "B", "C", "D"],
    }


def test_shortest_route_same_source_and_destination(client: FlaskClient) -> None:
    """Handles source == destination when node exists by returning 0 latency and persisting."""
    client.post("/nodes", json={"name": "ServerA"})
    resp = client.post(
        "/routes/shortest",
        json={"source": "ServerA", "destination": "ServerA"},
    )
    assert resp.status_code == 200
    assert resp.get_json() == {"total_latency": 0, "path": ["ServerA"]}

    history = client.get("/routes/history").get_json()
    assert len(history) == 1
    assert history[0]["total_latency"] == 0
    assert history[0]["path"] == ["ServerA"]


def test_shortest_route_no_path_returns_404_and_does_not_persist(client: FlaskClient) -> None:
    """Returns exact 404 message and skips history persistence when no path exists."""
    _build_sample_network(client)

    resp = client.post(
        "/routes/shortest",
        json={"source": "ServerA", "destination": "ServerE"},
    )
    assert resp.status_code == 404
    assert resp.get_json() == {"error": "No path exists between ServerA and ServerE"}
    assert client.get("/routes/history").get_json() == []


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"source": "ServerA"},
        {"destination": "ServerD"},
        {"source": "", "destination": "ServerD"},
        {"source": "ServerA", "destination": 123},
        {"source": "UnknownNode", "destination": "ServerD"},
        {"source": "ServerA", "destination": "UnknownNode"},
    ],
)
def test_shortest_route_invalid_or_missing_nodes_returns_400(
    client: FlaskClient,
    payload: dict,
) -> None:
    """Returns 400 and skips history persistence on invalid or non-existent nodes."""
    _build_sample_network(client)
    resp = client.post("/routes/shortest", json=payload)
    assert resp.status_code == 400
    assert "error" in resp.get_json()
    assert client.get("/routes/history").get_json() == []


def test_history_filtering(app: Flask, client: FlaskClient) -> None:
    """Supports source, destination, limit, date_from, date_to, and combined filters."""
    with app.app_context():
        records = [
            RouteHistory(
                source="ServerA",
                destination="ServerB",
                total_latency=10.0,
                path=["ServerA", "ServerB"],
                created_at=datetime(2026, 2, 10, 12, 0, 0, tzinfo=UTC),
            ),
            RouteHistory(
                source="ServerA",
                destination="ServerD",
                total_latency=23.4,
                path=["ServerA", "ServerB", "ServerD"],
                created_at=datetime(2026, 2, 15, 12, 0, 0, tzinfo=UTC),
            ),
            RouteHistory(
                source="ServerA",
                destination="ServerD",
                total_latency=20.0,
                path=["ServerA", "ServerC", "ServerD"],
                created_at=datetime(2026, 2, 20, 14, 32, 0, tzinfo=UTC),
            ),
            RouteHistory(
                source="ServerB",
                destination="ServerD",
                total_latency=10.9,
                path=["ServerB", "ServerD"],
                created_at=datetime(2026, 2, 25, 9, 0, 0, tzinfo=UTC),
            ),
        ]
        db.session.add_all(records)
        db.session.commit()

    # Filter by source
    by_source = client.get("/routes/history?source=ServerA").get_json()
    assert len(by_source) == 3

    # Filter by destination
    by_dest = client.get("/routes/history?destination=ServerD").get_json()
    assert len(by_dest) == 3

    # Filter by limit
    limited = client.get("/routes/history?limit=2").get_json()
    assert len(limited) == 2

    # Filter by inclusive date_from and date_to
    ranged = client.get(
        "/routes/history?date_from=2026-02-15T12:00:00Z&date_to=2026-02-20T14:32:00Z"
    ).get_json()
    assert len(ranged) == 2
    assert {item["created_at"] for item in ranged} == {
        "2026-02-15T12:00:00Z",
        "2026-02-20T14:32:00Z",
    }

    # Combined filters
    combined = client.get(
        "/routes/history?source=ServerA&destination=ServerD"
        "&date_from=2026-02-01T00:00:00Z&date_to=2026-02-28T23:59:59Z&limit=1"
    ).get_json()
    assert len(combined) == 1
    assert combined[0]["source"] == "ServerA"
    assert combined[0]["destination"] == "ServerD"


@pytest.mark.parametrize(
    "query_string",
    [
        "limit=0",
        "limit=-5",
        "limit=abc",
        "limit=1.5",
        "date_from=not-a-date",
        "date_to=2026-13-45",
    ],
)
def test_history_invalid_query_params_return_400(
    client: FlaskClient,
    query_string: str,
) -> None:
    """GET /routes/history returns 400 on invalid limit or malformed date filters."""
    resp = client.get(f"/routes/history?{query_string}")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_health_and_openapi_docs(client: FlaskClient) -> None:
    """GET /health returns ok and /docs + /openapi.json expose OpenAPI Swagger UI."""
    health = client.get("/health")
    assert health.status_code == 200
    assert health.get_json() == {"status": "ok"}

    docs = client.get("/docs")
    assert docs.status_code == 200
    assert b"swagger-ui" in docs.data.lower()

    spec = client.get("/openapi.json")
    assert spec.status_code == 200
    spec_json = spec.get_json()
    assert "openapi" in spec_json
    assert "/routes/shortest" in spec_json["paths"]
