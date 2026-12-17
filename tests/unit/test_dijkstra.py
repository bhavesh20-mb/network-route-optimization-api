"""Unit tests for the decoupled Dijkstra routing engine."""

from __future__ import annotations

import time

from app.services.routing_service import RouteResult, find_shortest_path


def test_direct_path() -> None:
    """Finds a simple single-hop directed path."""
    adjacency = {
        "ServerA": [("ServerB", 12.5)],
        "ServerB": [],
    }
    result = find_shortest_path(adjacency, "ServerA", "ServerB")
    assert result == RouteResult(total_latency=12.5, path=["ServerA", "ServerB"])


def test_multi_hop_shorter_than_direct_path() -> None:
    """Selects a multi-hop path when its cumulative latency is lower than a direct edge."""
    adjacency = {
        "ServerA": [("ServerB", 12.5), ("ServerD", 50.0)],
        "ServerB": [("ServerD", 10.9)],
        "ServerD": [],
    }
    result = find_shortest_path(adjacency, "ServerA", "ServerD")
    assert result is not None
    assert result.total_latency == 23.4
    assert result.path == ["ServerA", "ServerB", "ServerD"]


def test_disconnected_graph_returns_none() -> None:
    """Returns None when destination is unreachable from source."""
    adjacency = {
        "ServerA": [("ServerB", 5.0)],
        "ServerB": [],
        "ServerC": [("ServerD", 3.0)],
        "ServerD": [],
    }
    assert find_shortest_path(adjacency, "ServerA", "ServerD") is None


def test_directed_edges_are_not_bidirectional() -> None:
    """Treats edges strictly as directed (source -> destination)."""
    adjacency = {
        "ServerA": [("ServerB", 4.0)],
        "ServerB": [],
    }
    assert find_shortest_path(adjacency, "ServerB", "ServerA") is None


def test_graph_with_cycles() -> None:
    """Handles cyclic graphs cleanly without infinite loops and finds optimal path."""
    adjacency = {
        "A": [("B", 2.0)],
        "B": [("C", 3.0), ("D", 10.0)],
        "C": [("A", 1.0), ("D", 4.0)],
        "D": [],
    }
    result = find_shortest_path(adjacency, "A", "D")
    assert result == RouteResult(total_latency=9.0, path=["A", "B", "C", "D"])


def test_source_equals_destination() -> None:
    """Returns zero latency and single-node path when source equals destination."""
    adjacency = {
        "ServerA": [],
    }
    result = find_shortest_path(adjacency, "ServerA", "ServerA")
    assert result == RouteResult(total_latency=0, path=["ServerA"])
    assert result is not None
    assert result.total_latency == 0


def test_floating_point_precision() -> None:
    """Eliminates binary floating-point drift during path summation."""
    adjacency = {
        "A": [("B", 12.5)],
        "B": [("C", 10.9)],
        "C": [],
        "X": [("Y", 0.1)],
        "Y": [("Z", 0.2)],
        "Z": [],
    }
    result_ab = find_shortest_path(adjacency, "A", "C")
    assert result_ab is not None
    assert result_ab.total_latency == 23.4
    assert str(result_ab.total_latency) == "23.4"

    result_xy = find_shortest_path(adjacency, "X", "Z")
    assert result_xy is not None
    assert result_xy.total_latency == 0.3
    assert str(result_xy.total_latency) == "0.3"


def test_large_graph_performance() -> None:
    """Verifies O((V + E) log V) performance on a 1,000-node directed graph."""
    num_nodes = 1000
    adjacency: dict[str, list[tuple[str, float]]] = {f"N{i}": [] for i in range(num_nodes)}
    for i in range(num_nodes - 1):
        adjacency[f"N{i}"].append((f"N{i + 1}", 1.0))
        if i + 2 < num_nodes:
            adjacency[f"N{i}"].append((f"N{i + 2}", 1.5))
        if i + 5 < num_nodes:
            adjacency[f"N{i}"].append((f"N{i + 5}", 6.0))
        if i + 10 < num_nodes:
            adjacency[f"N{i}"].append((f"N{i + 10}", 12.0))
    # Direct expensive shortcut vs faster 2-step chain of 500-hop skips
    adjacency["N0"].append(("N999", 900.0))
    adjacency["N0"].append(("N500", 10.0))
    adjacency["N500"].append(("N999", 15.0))

    start = time.perf_counter()
    result = find_shortest_path(adjacency, "N0", "N999")
    elapsed = time.perf_counter() - start

    assert result == RouteResult(total_latency=25.0, path=["N0", "N500", "N999"])
    assert elapsed < 1.0
