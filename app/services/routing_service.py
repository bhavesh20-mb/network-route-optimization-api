"""Pure shortest-path routing engine using Dijkstra's algorithm."""

from __future__ import annotations

import heapq
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class RouteResult:
    """Computed minimum-latency path between two nodes."""

    total_latency: float | int
    path: list[str]


def find_shortest_path(
    adjacency: Mapping[str, Sequence[tuple[str, float]]],
    source: str,
    destination: str,
) -> RouteResult | None:
    """Compute the shortest directed path using Dijkstra's algorithm in O((V + E) log V).

    Accumulates edge latencies using ``Decimal`` to avoid binary floating-point drift.
    Returns ``None`` when ``destination`` is unreachable from ``source``.
    """
    if source == destination:
        return RouteResult(total_latency=0, path=[source])

    distances: dict[str, Decimal] = {source: Decimal("0")}
    previous: dict[str, str] = {}
    priority_queue: list[tuple[Decimal, str]] = [(Decimal("0"), source)]
    visited: set[str] = set()

    while priority_queue:
        current_dist, current_node = heapq.heappop(priority_queue)
        if current_node in visited:
            continue
        visited.add(current_node)

        if current_node == destination:
            break

        for neighbor, raw_weight in adjacency.get(current_node, ()):
            if neighbor in visited:
                continue
            candidate_dist = current_dist + Decimal(str(raw_weight))
            if neighbor not in distances or candidate_dist < distances[neighbor]:
                distances[neighbor] = candidate_dist
                previous[neighbor] = current_node
                heapq.heappush(priority_queue, (candidate_dist, neighbor))

    if destination not in distances:
        return None

    path: list[str] = []
    cursor: str | None = destination
    while cursor is not None:
        path.append(cursor)
        cursor = previous.get(cursor)
    path.reverse()

    total_decimal = distances[destination].normalize()
    total_latency: int | float = 0 if total_decimal == 0 else float(total_decimal)
    return RouteResult(total_latency=total_latency, path=path)
