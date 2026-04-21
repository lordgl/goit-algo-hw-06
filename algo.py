from __future__ import annotations

from collections import deque
import heapq
from time import perf_counter

from graph import Graph


def validate_station(graph: Graph, station: str) -> None:
    if station not in graph.adjacency:
        raise ValueError(f"Unknown station: '{station}'.")


def reconstruct_path(
    parents: dict[str, str | None],
    start: str,
    end: str,
) -> list[str]:
    if end not in parents:
        raise ValueError(f"No route found between '{start}' and '{end}'.")

    path: list[str] = []
    current: str | None = end

    while current is not None:
        path.append(current)
        current = parents[current]

    return list(reversed(path))


def path_travel_time(graph: Graph, path: list[str]) -> int:
    total_time = 0

    for station_a, station_b in zip(path, path[1:]):
        total_time += graph.adjacency[station_a][station_b]

    return total_time


def bfs_tree(graph: Graph, start: str) -> dict[str, str | None]:
    validate_station(graph, start)

    queue: deque[str] = deque([start])
    parents: dict[str, str | None] = {start: None}

    while queue:
        station = queue.popleft()
        for neighbor in sorted(graph.neighbors(station)):
            if neighbor not in parents:
                parents[neighbor] = station
                queue.append(neighbor)

    return parents


def bfs_path(graph: Graph, start: str, end: str) -> list[str]:
    validate_station(graph, start)
    validate_station(graph, end)
    parents = bfs_tree(graph, start)
    return reconstruct_path(parents, start, end)


def dfs_tree(graph: Graph, start: str) -> dict[str, str | None]:
    validate_station(graph, start)

    stack: list[str] = [start]
    parents: dict[str, str | None] = {start: None}
    visited: set[str] = set()

    while stack:
        station = stack.pop()
        if station in visited:
            continue

        visited.add(station)

        for neighbor in reversed(sorted(graph.neighbors(station))):
            if neighbor not in visited and neighbor not in parents:
                parents[neighbor] = station
                stack.append(neighbor)

    return parents


def dfs_path(graph: Graph, start: str, end: str) -> list[str]:
    validate_station(graph, start)
    validate_station(graph, end)
    parents = dfs_tree(graph, start)
    return reconstruct_path(parents, start, end)


def dijkstra_distances(graph: Graph, start: str) -> dict[str, int]:
    validate_station(graph, start)

    distances: dict[str, int] = {station: float("inf") for station in graph.stations}
    distances[start] = 0
    queue: list[tuple[int, str]] = [(0, start)]

    while queue:
        current_distance, station = heapq.heappop(queue)
        if current_distance > distances[station]:
            continue

        for neighbor, travel_time in graph.neighbors(station).items():
            candidate_distance = current_distance + travel_time
            if candidate_distance < distances[neighbor]:
                distances[neighbor] = candidate_distance
                heapq.heappush(queue, (candidate_distance, neighbor))

    return distances


def dijkstra_path(graph: Graph, start: str, end: str) -> tuple[int, list[str]]:
    validate_station(graph, start)
    validate_station(graph, end)

    queue: list[tuple[int, str]] = [(0, start)]
    best_times: dict[str, int] = {station: float("inf") for station in graph.stations}
    parents: dict[str, str | None] = {start: None}
    best_times[start] = 0

    while queue:
        total_time, station = heapq.heappop(queue)
        if station == end:
            return total_time, reconstruct_path(parents, start, end)

        if total_time > best_times[station]:
            continue

        for neighbor, travel_time in graph.neighbors(station).items():
            candidate_time = total_time + travel_time
            if candidate_time < best_times[neighbor]:
                best_times[neighbor] = candidate_time
                parents[neighbor] = station
                heapq.heappush(queue, (candidate_time, neighbor))

    raise ValueError(f"No route found between '{start}' and '{end}'.")


def all_pairs_shortest_distances(graph: Graph) -> dict[str, dict[str, int]]:
    return {
        station: dijkstra_distances(graph, station)
        for station in graph.stations
    }


def benchmark_algorithms(
    graph: Graph,
    repeats: int = 2000,
) -> dict[str, dict[str, float | int]]:
    stations = graph.stations
    source_count = len(stations)
    scanned_station_count = source_count * source_count * repeats

    benchmarks = {
        "BFS": lambda start: bfs_tree(graph, start),
        "DFS": lambda start: dfs_tree(graph, start),
        "Dijkstra": lambda start: dijkstra_distances(graph, start),
    }

    results: dict[str, dict[str, float | int]] = {}

    for name, runner in benchmarks.items():
        started_at = perf_counter()

        for _ in range(repeats):
            for station in stations:
                runner(station)

        elapsed_seconds = perf_counter() - started_at
        results[name] = {
            "repeats": repeats,
            "sources": source_count,
            "total_seconds": elapsed_seconds,
            "average_per_source_seconds": elapsed_seconds / (repeats * source_count),
            "average_per_station_seconds": elapsed_seconds / scanned_station_count,
        }

    return results
