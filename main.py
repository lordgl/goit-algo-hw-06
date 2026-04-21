from pathlib import Path

from graph import load_graph_from_file
from ui import (
    print_adjacency_matrix,
    print_algorithm_comparison,
    print_algorithm_timing_comparison,
    print_all_pairs_shortest_distances,
    print_degree_chart,
    print_dijkstra_route,
    print_graph,
    print_route_timeline,
    print_top_stations,
    prompt_route,
)


def main() -> None:
    data_file = Path(__file__).with_name("graph.txt")
    graph = load_graph_from_file(data_file)
    start, end = prompt_route(
        graph,
        default_start="Central Station",
        default_end="Airport",
    )

    print_graph(graph)
    print_top_stations(graph)
    print_degree_chart(graph)
    print_adjacency_matrix(graph)
    print_algorithm_comparison(graph, start, end)
    print_dijkstra_route(graph, start, end)
    print_route_timeline(graph, start, end)
    print_algorithm_timing_comparison(graph)
    print_all_pairs_shortest_distances(graph)
    print()


if __name__ == "__main__":
    main()
