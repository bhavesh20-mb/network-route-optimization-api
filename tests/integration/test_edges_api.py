"""Integration tests for /edges management endpoints."""

from __future__ import annotations

import pytest
from flask.testing import FlaskClient


def _seed_nodes(client: FlaskClient, *names: str) -> None:
    for name in names:
        resp = client.post("/nodes", json={"name": name})
        assert resp.status_code == 201


def test_create_edge_success(client: FlaskClient) -> None:
    """POST /edges creates a directed edge and returns 201."""
    _seed_nodes(client, "ServerA", "ServerB")
    resp = client.post(
        "/edges",
        json={"source": "ServerA", "destination": "ServerB", "latency": 12.5},
    )
    assert resp.status_code == 201
    assert resp.get_json() == {
        "id": 1,
        "source": "ServerA",
        "destination": "ServerB",
        "latency": 12.5,
    }


def test_create_reverse_directed_edge_allowed(client: FlaskClient) -> None:
    """POST /edges allows reverse direction edge (B -> A) alongside (A -> B)."""
    _seed_nodes(client, "ServerA", "ServerB")
    r1 = client.post("/edges", json={"source": "ServerA", "destination": "ServerB", "latency": 10})
    r2 = client.post("/edges", json={"source": "ServerB", "destination": "ServerA", "latency": 15})
    assert r1.status_code == 201
    assert r2.status_code == 201


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"source": "ServerA", "destination": "ServerB"},
        {"source": "ServerA", "latency": 5.0},
        {"destination": "ServerB", "latency": 5.0},
        {"source": "", "destination": "ServerB", "latency": 5.0},
        {"source": "ServerA", "destination": "   ", "latency": 5.0},
    ],
)
def test_create_edge_missing_or_blank_fields_returns_400(
    client: FlaskClient,
    payload: dict,
) -> None:
    """POST /edges returns 400 when required fields are missing or blank."""
    _seed_nodes(client, "ServerA", "ServerB")
    resp = client.post("/edges", json=payload)
    assert resp.status_code == 400
    assert "error" in resp.get_json()


@pytest.mark.parametrize(
    "bad_latency",
    [0, 0.0, -1, -12.5, "12.5", True, False, None, [5.0]],
)
def test_create_edge_invalid_latency_returns_400(
    client: FlaskClient,
    bad_latency: object,
) -> None:
    """POST /edges rejects latency <= 0, booleans, strings, or non-numeric types."""
    _seed_nodes(client, "ServerA", "ServerB")
    resp = client.post(
        "/edges",
        json={"source": "ServerA", "destination": "ServerB", "latency": bad_latency},
    )
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_create_duplicate_edge_returns_400(client: FlaskClient) -> None:
    """POST /edges rejects duplicate directed edges."""
    _seed_nodes(client, "ServerA", "ServerB")
    payload = {"source": "ServerA", "destination": "ServerB", "latency": 12.5}
    assert client.post("/edges", json=payload).status_code == 201
    dup = client.post("/edges", json=payload)
    assert dup.status_code == 400
    assert "error" in dup.get_json()


def test_create_edge_non_existent_nodes_returns_400(client: FlaskClient) -> None:
    """POST /edges returns 400 when source or destination node does not exist."""
    _seed_nodes(client, "ServerA")
    r1 = client.post(
        "/edges",
        json={"source": "ServerA", "destination": "Missing", "latency": 5.0},
    )
    r2 = client.post(
        "/edges",
        json={"source": "Missing", "destination": "ServerA", "latency": 5.0},
    )
    assert r1.status_code == 400
    assert r2.status_code == 400


def test_create_edge_self_loop_returns_400(client: FlaskClient) -> None:
    """POST /edges rejects self-loops (source == destination)."""
    _seed_nodes(client, "ServerA")
    resp = client.post(
        "/edges",
        json={"source": "ServerA", "destination": "ServerA", "latency": 5.0},
    )
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_list_and_delete_edge(client: FlaskClient) -> None:
    """GET /edges lists edges and DELETE /edges/<id> removes an edge."""
    assert client.get("/edges").get_json() == []

    _seed_nodes(client, "ServerA", "ServerB")
    created = client.post(
        "/edges",
        json={"source": "ServerA", "destination": "ServerB", "latency": 8.5},
    ).get_json()

    listed = client.get("/edges")
    assert listed.status_code == 200
    assert listed.get_json() == [created]

    del_resp = client.delete(f"/edges/{created['id']}")
    assert del_resp.status_code in (200, 204)

    assert client.get("/edges").get_json() == []


def test_delete_non_existent_edge_returns_404(client: FlaskClient) -> None:
    """DELETE /edges/<id> returns 404 when edge ID does not exist."""
    resp = client.delete("/edges/9999")
    assert resp.status_code == 404
    assert "error" in resp.get_json()
