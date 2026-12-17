"""Integration tests for /nodes management endpoints."""

from __future__ import annotations

import pytest
from flask.testing import FlaskClient


def test_create_node_success(client: FlaskClient) -> None:
    """POST /nodes creates a node and returns 201 with id and name."""
    resp = client.post("/nodes", json={"name": "ServerA"})
    assert resp.status_code == 201
    data = resp.get_json()
    assert data == {"id": 1, "name": "ServerA"}


def test_create_duplicate_node_returns_400(client: FlaskClient) -> None:
    """POST /nodes rejects duplicate node names with 400 Bad Request."""
    assert client.post("/nodes", json={"name": "ServerA"}).status_code == 201
    dup = client.post("/nodes", json={"name": "ServerA"})
    assert dup.status_code == 400
    assert "error" in dup.get_json()


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": ""},
        {"name": "   "},
        {"name": "A" * 256},
        {"name": 123},
        {"name": True},
        {"name": None},
        {"name": ["ServerA"]},
    ],
)
def test_create_node_invalid_name_returns_400(client: FlaskClient, payload: dict) -> None:
    """POST /nodes returns 400 for missing, empty, whitespace, too-long, or non-string names."""
    resp = client.post("/nodes", json=payload)
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_create_node_missing_json_content_type_returns_400(client: FlaskClient) -> None:
    """POST /nodes returns 400 when Content-Type is not application/json."""
    resp = client.post("/nodes", data="name=ServerA")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_create_node_malformed_json_returns_400(client: FlaskClient) -> None:
    """POST /nodes returns 400 when body contains malformed JSON."""
    resp = client.post("/nodes", data="{invalid", content_type="application/json")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_list_nodes(client: FlaskClient) -> None:
    """GET /nodes lists all existing nodes in deterministic order."""
    empty_resp = client.get("/nodes")
    assert empty_resp.status_code == 200
    assert empty_resp.get_json() == []

    client.post("/nodes", json={"name": "ServerA"})
    client.post("/nodes", json={"name": "ServerB"})

    resp = client.get("/nodes")
    assert resp.status_code == 200
    assert resp.get_json() == [
        {"id": 1, "name": "ServerA"},
        {"id": 2, "name": "ServerB"},
    ]


def test_delete_node_cascades_edges(client: FlaskClient) -> None:
    """DELETE /nodes/<id> removes the node and cascades deletion of connected edges."""
    client.post("/nodes", json={"name": "ServerA"})
    node_b = client.post("/nodes", json={"name": "ServerB"}).get_json()
    client.post("/nodes", json={"name": "ServerC"})

    client.post("/edges", json={"source": "ServerA", "destination": "ServerB", "latency": 5.0})
    client.post("/edges", json={"source": "ServerB", "destination": "ServerC", "latency": 7.0})
    client.post("/edges", json={"source": "ServerA", "destination": "ServerC", "latency": 15.0})

    del_resp = client.delete(f"/nodes/{node_b['id']}")
    assert del_resp.status_code in (200, 204)

    nodes_resp = client.get("/nodes")
    assert nodes_resp.status_code == 200
    assert [n["name"] for n in nodes_resp.get_json()] == ["ServerA", "ServerC"]

    edges_resp = client.get("/edges")
    assert edges_resp.status_code == 200
    edges = edges_resp.get_json()
    assert len(edges) == 1
    assert edges[0]["source"] == "ServerA"
    assert edges[0]["destination"] == "ServerC"


def test_delete_non_existent_node_returns_404(client: FlaskClient) -> None:
    """DELETE /nodes/<id> returns 404 when node ID does not exist."""
    resp = client.delete("/nodes/9999")
    assert resp.status_code == 404
    assert "error" in resp.get_json()
