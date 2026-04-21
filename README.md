# GOIT Algo HW 06

Interactive transport-graph homework project with:

- graph loading from `graph.txt`
- BFS, DFS, and Dijkstra algorithms
- route comparison and timing benchmarks
- colored terminal output via `colorama`

## Project Structure

- `main.py` - entry point
- `graph.py` - graph data structure and file loader
- `algo.py` - graph algorithms and benchmarks
- `ui.py` - terminal UI and `colorama` formatting
- `graph.txt` - transport network data
- `requirements.txt` - Python dependencies

## Local Environment

This project is configured to use a local virtual environment inside this folder:

```bash
cd goit-algo-hw-06
source .venv/bin/activate
```

If the environment does not exist yet, create it with:

```bash
UV_CACHE_DIR=/tmp/uv-cache uv venv .venv
```

## Install Dependencies

Install the required package:

```bash
UV_CACHE_DIR=/tmp/uv-cache uv pip install --python .venv/bin/python -r requirements.txt
```

## Run

From inside `goit-algo-hw-06`:

```bash
source .venv/bin/activate
python main.py
```

## What The Program Shows

- graph overview
- top connected stations
- adjacency matrix
- DFS vs BFS vs Dijkstra path comparison
- Dijkstra route timeline
- algorithm timing comparison
- all-pairs shortest travel times

## Notes

- The timing benchmark repeats algorithm runs many times because the graph is small and one run is too fast for a stable comparison.
- If `colorama` is missing, install dependencies from `requirements.txt` before running the program.
