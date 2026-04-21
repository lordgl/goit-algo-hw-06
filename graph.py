from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Graph:
    adjacency: dict[str, dict[str, int]] = field(default_factory=dict)

    def add_edge(
        self,
        station_a: str,
        station_b: str,
        travel_time: int,
        bidirectional: bool = True,
    ) -> None:
        self.adjacency.setdefault(station_a, {})[station_b] = travel_time

        if bidirectional:
            self.adjacency.setdefault(station_b, {})[station_a] = travel_time

    @property
    def stations(self) -> list[str]:
        return sorted(self.adjacency)

    @property
    def station_count(self) -> int:
        return len(self.adjacency)

    @property
    def edge_count(self) -> int:
        return sum(len(neighbors) for neighbors in self.adjacency.values()) // 2

    def degree(self, station: str) -> int:
        return len(self.adjacency.get(station, {}))

    def neighbors(self, station: str) -> dict[str, int]:
        return self.adjacency.get(station, {})


def load_graph_from_file(file_path: Path) -> Graph:
    graph = Graph()

    with file_path.open("r", encoding="utf-8") as source:
        for line_number, raw_line in enumerate(source, start=1):
            line = raw_line.strip()

            if not line or line.startswith("#"):
                continue

            parts = [part.strip() for part in line.split("|")]
            if len(parts) != 3:
                raise ValueError(
                    f"Invalid format in {file_path.name} on line {line_number}: {raw_line!r}"
                )

            station_a, station_b, travel_time_text = parts
            graph.add_edge(
                station_a=station_a,
                station_b=station_b,
                travel_time=int(travel_time_text),
            )

    return graph
