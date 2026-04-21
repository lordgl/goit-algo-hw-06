from colorama import Fore, Style, init

from algo import (
    all_pairs_shortest_distances,
    benchmark_algorithms,
    bfs_path,
    dfs_path,
    dijkstra_path,
    path_travel_time,
)
from graph import Graph

init(autoreset=True)

TITLE_COLOR = Fore.CYAN + Style.BRIGHT
ACCENT_COLOR = Fore.MAGENTA + Style.BRIGHT
VALUE_COLOR = Fore.YELLOW + Style.BRIGHT
MUTED_COLOR = Fore.WHITE + Style.DIM
SUCCESS_COLOR = Fore.GREEN + Style.BRIGHT
WARNING_COLOR = Fore.RED + Style.BRIGHT
BFS_COLOR = Fore.CYAN + Style.BRIGHT
DFS_COLOR = Fore.YELLOW + Style.BRIGHT
DIJKSTRA_COLOR = Fore.GREEN + Style.BRIGHT


def print_section_title(title: str) -> None:
    print()
    print(TITLE_COLOR + title)
    print(MUTED_COLOR + "-" * len(title))


def paint(text: str, color: str) -> str:
    return color + text + Style.RESET_ALL


def color_cell(text: str, width: int, color: str, align: str = "<") -> str:
    if align == ">":
        padded = f"{text:>{width}}"
    else:
        padded = f"{text:<{width}}"
    return paint(padded, color)


def highlight(text: str, color: str = VALUE_COLOR) -> str:
    return paint(text, color)


def format_path(path: list[str]) -> str:
    arrows = MUTED_COLOR + " -> " + Style.RESET_ALL
    return arrows.join(path)


def format_seconds(seconds: float) -> str:
    if seconds >= 1:
        return f"{seconds:.4f} s"
    if seconds >= 0.001:
        return f"{seconds * 1000:.4f} ms"
    return f"{seconds * 1_000_000:.4f} us"


def resolve_station_name(graph: Graph, raw_value: str, default: str) -> str:
    candidate = raw_value.strip()
    if not candidate:
        return default

    station_map = {station.casefold(): station for station in graph.stations}
    return station_map.get(candidate.casefold(), candidate)


def prompt_route(graph: Graph, default_start: str, default_end: str) -> tuple[str, str]:
    print_section_title("Interactive Route Selection")
    print(ACCENT_COLOR + "Available stations:")
    print(", ".join(graph.stations))
    print(MUTED_COLOR + "Press Enter to keep the default value.")

    try:
        start = resolve_station_name(
            graph,
            input(f"Start station [{default_start}]: "),
            default_start,
        )
        end = resolve_station_name(
            graph,
            input(f"End station [{default_end}]: "),
            default_end,
        )
    except EOFError:
        print(WARNING_COLOR + "No input detected, using the default route.")
        return default_start, default_end

    if start not in graph.stations:
        print(
            WARNING_COLOR
            + f"Unknown station '{start}', using default start: {default_start}"
        )
        start = default_start

    if end not in graph.stations:
        print(
            WARNING_COLOR
            + f"Unknown station '{end}', using default end: {default_end}"
        )
        end = default_end

    return start, end


def print_graph(graph: Graph) -> None:
    print_section_title("City Transport Graph")
    print(f"Stations: {highlight(str(graph.station_count))}")
    print(f"Connections: {highlight(str(graph.edge_count))}")
    print()

    for station in graph.stations:
        formatted_neighbors = ", ".join(
            f"{neighbor} ({highlight(str(travel_time))} min)"
            for neighbor, travel_time in sorted(graph.neighbors(station).items())
        )
        print(f"{ACCENT_COLOR}{station}{Style.RESET_ALL} -> {formatted_neighbors}")


def print_top_stations(graph: Graph, limit: int = 3) -> None:
    print_section_title("Most Connected Stations")

    ranked = sorted(
        graph.stations,
        key=lambda station: (-graph.degree(station), station),
    )

    for station in ranked[:limit]:
        print(
            f"- {ACCENT_COLOR}{station}{Style.RESET_ALL}: "
            f"{highlight(str(graph.degree(station)))} connections"
        )


def print_degree_chart(graph: Graph) -> None:
    print_section_title("Station Connectivity Chart")

    ranked = sorted(
        graph.stations,
        key=lambda station: (-graph.degree(station), station),
    )

    for station in ranked:
        bar = SUCCESS_COLOR + "#" * graph.degree(station) + Style.RESET_ALL
        print(
            f"{ACCENT_COLOR}{station:<18}{Style.RESET_ALL} | "
            f"{bar} ({highlight(str(graph.degree(station)))})"
        )


def print_adjacency_matrix(graph: Graph) -> None:
    print_section_title("Adjacency Matrix")

    stations = graph.stations
    labels = {station: f"S{index + 1}" for index, station in enumerate(stations)}

    print(ACCENT_COLOR + "Legend:")
    for station in stations:
        print(f"{paint(labels[station], VALUE_COLOR):>2} = {station}")

    print()
    header = "     " + "".join(f"{labels[station]:>5}" for station in stations)
    print(ACCENT_COLOR + header)

    for station in stations:
        row = [f"{labels[station]:>4} "]
        for other_station in stations:
            if station == other_station:
                cell = MUTED_COLOR + "  -  " + Style.RESET_ALL
            else:
                travel_time = graph.neighbors(station).get(other_station)
                cell = (
                    VALUE_COLOR + f"{travel_time:>5}" + Style.RESET_ALL
                    if travel_time is not None
                    else MUTED_COLOR + "    ." + Style.RESET_ALL
                )
            row.append(cell)
        print(paint(row[0], ACCENT_COLOR) + "".join(row[1:]))


def print_route_timeline(graph: Graph, start: str, end: str) -> None:
    total_time, path = dijkstra_path(graph, start, end)
    print_section_title(f"Route Timeline: {start} -> {end}")

    elapsed = 0
    print(f"Start at {ACCENT_COLOR}{path[0]}{Style.RESET_ALL} (0 min)")

    for current_station, next_station in zip(path, path[1:]):
        segment_time = graph.neighbors(current_station)[next_station]
        elapsed += segment_time
        print(MUTED_COLOR + "  |")
        print(
            f"  +-- {ACCENT_COLOR}{current_station}{Style.RESET_ALL} -> "
            f"{ACCENT_COLOR}{next_station}{Style.RESET_ALL}: "
            f"{highlight(str(segment_time))} min "
            f"(total: {highlight(str(elapsed))} min)"
        )

    print(
        f"Arrive at {SUCCESS_COLOR}{path[-1]}{Style.RESET_ALL} "
        f"({highlight(str(total_time))} min)"
    )


def print_dijkstra_route(graph: Graph, start: str, end: str) -> None:
    total_time, path = dijkstra_path(graph, start, end)
    print_section_title("Dijkstra Shortest Route")
    print(
        f"From {ACCENT_COLOR}{start}{Style.RESET_ALL} to "
        f"{ACCENT_COLOR}{end}{Style.RESET_ALL}:"
    )
    print(format_path(path))
    print(f"Total travel time: {highlight(str(total_time))} minutes")


def print_algorithm_comparison(graph: Graph, start: str, end: str) -> None:
    print_section_title(f"DFS vs BFS vs Dijkstra: {start} -> {end}")

    bfs_result = bfs_path(graph, start, end)
    dfs_result = dfs_path(graph, start, end)
    dijkstra_time, dijkstra_result = dijkstra_path(graph, start, end)

    algorithms = [
        ("BFS", bfs_result, path_travel_time(graph, bfs_result), "fewest edges"),
        ("DFS", dfs_result, path_travel_time(graph, dfs_result), "depth-first traversal"),
        ("Dijkstra", dijkstra_result, dijkstra_time, "minimum total travel time"),
    ]

    print(ACCENT_COLOR + f"{'Algorithm':<10} {'Edges':<7} {'Time':<7} Path")
    print(MUTED_COLOR + f"{'-' * 10} {'-' * 7} {'-' * 7} {'-' * 40}")

    algorithm_colors = {
        "BFS": BFS_COLOR,
        "DFS": DFS_COLOR,
        "Dijkstra": DIJKSTRA_COLOR,
    }

    for name, path, total_time, focus in algorithms:
        print(
            f"{color_cell(name, 10, algorithm_colors[name])} "
            f"{color_cell(str(len(path) - 1), 7, VALUE_COLOR)} "
            f"{color_cell(str(total_time), 7, VALUE_COLOR)} "
            f"{format_path(path)}"
        )
        print(f"{'':<26}{MUTED_COLOR}principle: {focus}")


def print_all_pairs_shortest_distances(graph: Graph) -> None:
    print_section_title("All-Pairs Shortest Travel Times")

    stations = graph.stations
    distances = all_pairs_shortest_distances(graph)
    labels = {station: f"S{index + 1}" for index, station in enumerate(stations)}

    print(ACCENT_COLOR + "Legend:")
    for station in stations:
        print(f"{paint(labels[station], VALUE_COLOR):>2} = {station}")

    print()
    header = "     " + "".join(f"{labels[station]:>5}" for station in stations)
    print(ACCENT_COLOR + header)

    for station in stations:
        row = [f"{labels[station]:>4} "]
        for other_station in stations:
            value = distances[station][other_station]
            cell = (
                VALUE_COLOR + f"{value:>5}" + Style.RESET_ALL
                if station != other_station
                else SUCCESS_COLOR + "  0  " + Style.RESET_ALL
            )
            row.append(cell)
        print(paint(row[0], ACCENT_COLOR) + "".join(row[1:]))


def print_algorithm_timing_comparison(graph: Graph, repeats: int = 2000) -> None:
    print_section_title("Algorithm Timing Comparison")

    results = benchmark_algorithms(graph, repeats=repeats)
    print(
        f"Each algorithm was executed for every start station "
        f"{highlight(str(repeats))} times to reduce timer noise on this small graph."
    )
    print(
        ACCENT_COLOR
        + f"{'Algorithm':<10} {'Total':<14} {'Avg / start node':<18} "
        f"{'Avg / station':<16}"
    )
    print(MUTED_COLOR + f"{'-' * 10} {'-' * 14} {'-' * 18} {'-' * 16}")

    algorithm_colors = {
        "BFS": BFS_COLOR,
        "DFS": DFS_COLOR,
        "Dijkstra": DIJKSTRA_COLOR,
    }

    for name in ("BFS", "DFS", "Dijkstra"):
        metrics = results[name]
        print(
            f"{color_cell(name, 10, algorithm_colors[name])} "
            f"{color_cell(format_seconds(float(metrics['total_seconds'])), 14, VALUE_COLOR)} "
            f"{color_cell(format_seconds(float(metrics['average_per_source_seconds'])), 18, VALUE_COLOR)} "
            f"{color_cell(format_seconds(float(metrics['average_per_station_seconds'])), 16, VALUE_COLOR)}"
        )
