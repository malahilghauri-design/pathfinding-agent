# Heuristic Graph Pathfinding Agent

An optimization search framework that lets virtual agents navigate grid
mazes. A* Search and Dijkstra's algorithm are implemented from scratch,
tested across maze sizes and obstacle densities, and compared with a
tabular Q-learning agent.

Author: Malahil Ghauri. Internship Task 3. Built 10 Dec 2026.

## Headline comparison

Question: how much search does the heuristic save on identical
mazes? Aggregated 12 December 2026 with
`python3 scripts/run_comparison.py` from `results/metrics.csv`: 60
synthetic solvable mazes, sizes 10, 20 and 30, obstacle densities
0.10 to 0.40, 5 trials per setting, each maze solved by both exact
algorithms. Full data: `results/comparison.json`. Figure:
`results/comparison.png`.

| Condition | Success | Mean path length | Mean expanded nodes | Mean runtime |
| --- | --- | --- | --- | --- |
| A* with Manhattan heuristic | 60/60 = 1.000 | 39.0 | 225.6 | 0.475 ms |
| Dijkstra, no heuristic | 60/60 = 1.000 | 39.0 | 332.4 | 0.604 ms |
| Q-learning, 3,000 episodes, 2 mazes | 2/2 greedy paths optimal | 18 and 38 | not applicable | 147.9 and 428.8 ms training |

Honest reading: path lengths agree on all 60 paired mazes, A*
expands fewer nodes on 58 of 60, and the mean expanded-node
reduction is 28.67%. Success is 1.000 by construction because the
generator retries until a maze is solvable. Runtime is
sub-millisecond and noisy on a shared machine, so expanded nodes is
the reliable measure. Claims and evidence: `docs/CLAIMS_LEDGER.md`.
Reproduction steps: `REPRODUCIBILITY.md`.

## Demo

Open `demo/index.html` locally, or view the raw file at
https://raw.githubusercontent.com/malahilghauri-design/pathfinding-agent/main/demo/index.html
The demo replays the recorded benchmark below by maze size and density; `viewer.html` remains the interactive search animator.

## What it does

A maze is a grid of free cells and walls. The agent starts in the
top-left corner and must reach the bottom-right corner. The project:

• Generates solvable mazes at obstacle densities 0.10, 0.20, 0.30 and
  0.40, in sizes 10x10, 20x20 and 30x30, from fixed seeds.
• Runs A* and Dijkstra on every maze and records path length, runtime
  and expanded nodes.
• Trains a Q-learning agent on two mazes and compares its greedy path
  with the optimal path.
• Exports maze images with the found path and comparison plots of
  runtime and expanded nodes against obstacle density.
• Ships an interactive viewer (`viewer.html`) that animates the search
  step by step in the browser.

## Algorithms

A* Search: best-first search with the Manhattan distance heuristic.
The priority of a node is the cost from the start plus the estimated
cost to the goal, so the search aims at the goal. Optimal on this grid
because the heuristic never overestimates the true cost.

Dijkstra's algorithm: the same search with no heuristic. The priority
is only the cost from the start, so it expands in every direction
equally. Always optimal, but it explores far more nodes than A*.

Q-learning: a tabular agent that learns by trial and error. Each step
costs -1, bumping into a wall costs -10, reaching the goal pays +100.
After 3,000 training episodes the greedy policy is rolled out from the
start. It is a learning baseline, not an exact search: it can loop or
get stuck, and it carries no optimality guarantee.

All three are written from scratch and use only the Python standard
library. Flask serves the HTTP API and matplotlib draws the plots.

## How to run

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/python run.py
```

`run.py` runs the full benchmark, writes `results/metrics.csv` and
`results/qlearning.csv`, and generates the maze images and comparison
plots under `results/`. To run the tests:

```bash
./venv/bin/python -m pytest tests -v
```

Open `viewer.html` in a browser for the interactive maze viewer. It
needs no server and no internet connection.

## Measured results

Mean over 5 mazes per setting. Each search was timed 5 times and the
mean runtime is reported. Runtime is sub-millisecond and noisy;
expanded nodes is the stable efficiency measure.

| Size  | Density | Algorithm | Success | Path length | Runtime (ms) | Expanded |
|-------|---------|-----------|---------|-------------|--------------|----------|
| 10x10 | 0.10    | A*        | 1.00    | 18.0        | 0.18         | 90.6     |
| 10x10 | 0.10    | Dijkstra  | 1.00    | 18.0        | 0.16         | 93.4     |
| 10x10 | 0.20    | A*        | 1.00    | 18.0        | 0.15         | 77.6     |
| 10x10 | 0.20    | Dijkstra  | 1.00    | 18.0        | 0.14         | 83.2     |
| 10x10 | 0.30    | A*        | 1.00    | 18.0        | 0.09         | 48.4     |
| 10x10 | 0.30    | Dijkstra  | 1.00    | 18.0        | 0.10         | 66.4     |
| 10x10 | 0.40    | A*        | 1.00    | 19.2        | 0.08         | 42.8     |
| 10x10 | 0.40    | Dijkstra  | 1.00    | 19.2        | 0.08         | 56.2     |
| 20x20 | 0.10    | A*        | 1.00    | 38.0        | 0.64         | 304.4     |
| 20x20 | 0.10    | Dijkstra  | 1.00    | 38.0        | 0.66         | 357.4     |
| 20x20 | 0.20    | A*        | 1.00    | 38.0        | 0.46         | 217.6     |
| 20x20 | 0.20    | Dijkstra  | 1.00    | 38.0        | 0.56         | 316.2     |
| 20x20 | 0.30    | A*        | 1.00    | 38.4        | 0.26         | 129.4     |
| 20x20 | 0.30    | Dijkstra  | 1.00    | 38.4        | 0.43         | 249.2     |
| 20x20 | 0.40    | A*        | 1.00    | 43.2        | 0.26         | 136.8     |
| 20x20 | 0.40    | Dijkstra  | 1.00    | 43.2        | 0.34         | 208.0     |
| 30x30 | 0.10    | A*        | 1.00    | 58.0        | 1.58         | 709.4     |
| 30x30 | 0.10    | Dijkstra  | 1.00    | 58.0        | 1.56         | 811.0     |
| 30x30 | 0.20    | A*        | 1.00    | 58.0        | 1.04         | 482.6     |
| 30x30 | 0.20    | Dijkstra  | 1.00    | 58.0        | 1.38         | 719.0     |
| 30x30 | 0.30    | A*        | 1.00    | 58.4        | 0.51         | 238.6     |
| 30x30 | 0.30    | Dijkstra  | 1.00    | 58.4        | 1.07         | 592.8     |
| 30x30 | 0.40    | A*        | 1.00    | 62.8        | 0.46         | 229.4     |
| 30x30 | 0.40    | Dijkstra  | 1.00    | 62.8        | 0.76         | 435.8     |

Q-learning (3,000 training episodes, 0.20 density):

| Size  | Train episodes reaching goal | Training time (ms) | Greedy path | Optimal path |
|-------|------------------------------|--------------------|-------------|--------------|
| 10x10 | 2,995 / 3,000                | 147.9              | 18          | 18           |
| 20x20 | 2,904 / 3,000                | 428.8              | 38          | 38           |

## What the numbers say

• Both exact algorithms always found the optimal path. A* and Dijkstra
  returned the same path length in all 60 paired runs (0 mismatches).
• A* expanded fewer nodes than Dijkstra in every one of the 24
  settings, and the gap grows with size and density. On 30x30 at 0.30
  density, A* expanded 238.6 nodes against Dijkstra's 592.8, a 60%
  reduction.
• Expanded nodes fall as density rises, because walls remove searchable
  cells, while path length rises, because detours grow. On 30x30 the
  mean path grows from 58.0 steps at 0.10 density to 62.8 at 0.40.
• Q-learning matched the optimal path on both mazes it was tested on,
  after 3,000 training episodes. It is far slower than exact search
  (428 ms of training on 20x20 against about 1 ms for A*) and its
  greedy policy can loop or stall on harder mazes.
• Success is 1.00 by construction: the maze generator retries until the
  maze is solvable, so every benchmark maze has a path.

## Methodology

Mazes are generated with fixed seeds (3 sizes x 4 densities x 5 trials),
each retried until solvable. Both algorithms run on the same mazes.
Each search is timed 5 times and the mean is reported. All 120 runs are
saved in `results/metrics.csv`. Optimality is verified by pairing every
A* run with the Dijkstra run on the same maze: 60 pairs, 0 path-length
mismatches. The test suite checks the optimal path on a known maze,
A* vs Dijkstra agreement on random mazes, maze solvability and
reproducibility, Q-learning on an open maze, and the API surface
including authentication, authorization, and validation failures.
22 tests, all passing. Python 3.12; the algorithms use only the
standard library, Flask serves the API, and matplotlib draws plots.

## Limitations

• Movement is 4-directional with uniform cost. There is no diagonal
  movement and no weighted terrain.
• Mazes are random, not real maps.
• Q-learning was tested on two settings only and carries no optimality
  guarantee.
• Runtimes were measured on a shared virtual machine and are noisy at
  sub-millisecond scale. Expanded nodes is the reliable comparison.
• Five trials per setting is a small sample; more trials would tighten
  the means.

## HTTP API

`api.py` serves the algorithms over HTTP. Start it with:

```bash
PATHFINDER_READ_KEY=your-read-key PATHFINDER_ADMIN_KEY=your-admin-key \
  ./venv/bin/python api.py
```

It binds 127.0.0.1:5002 by default. Without the environment variables
it falls back to the local development keys `dev-read-key` and
`dev-admin-key`, which are for local use only. Keys are sent in the
`X-API-Key` header. The read key can solve mazes; the admin key can
also run benchmarks. A missing or wrong key returns 401, and a read
key on the benchmark endpoint returns 403.

Health check, no key needed:

```bash
curl http://127.0.0.1:5002/health
```

Solve a generated maze with A* (use `"dijkstra"` or `"qlearning"` for
the other algorithms; an explicit `"grid"` of 0 and 1 cells is also
accepted, with optional `"start"` and `"goal"`):

```bash
curl -X POST http://127.0.0.1:5002/solve \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-read-key" \
  -d '{"algorithm": "astar", "size": 10, "density": 0.2, "seed": 42}'
```

Run a small bounded benchmark, admin key only:

```bash
curl -X POST http://127.0.0.1:5002/benchmark \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-admin-key" \
  -d '{"sizes": [10, 20], "densities": [0.1, 0.3], "trials": 2}'
```

Validation is strict: explicit grids up to 100x100, generated mazes up
to 50x50 with density from 0 to 0.9, Q-learning up to 20x20 and 5,000
episodes, start and goal inside the grid and off walls, algorithm
names whitelisted, bodies capped at 256 KB, and authenticated requests
rate limited to 60 per minute per client. Errors are generic JSON with
no stack traces, and every response carries security headers. The API
never rewrites the saved benchmark results. Design detail is in
`ARCHITECTURE.md`, requirements in `PRD.md`, and the threat model in
`SECURITY.md`.

## Files

• `maze.py`: maze generation, neighbours, solvability check
• `algorithms.py`: A* and Dijkstra, from scratch, with expansion traces
• `qlearning.py`: tabular Q-learning agent
• `benchmark.py`: benchmark runner and Q-learning evaluation
• `visualize.py`: maze images and comparison plots
• `run.py`: full experiment, benchmark, Q-learning, figures
• `api.py`: Flask HTTP API with key authentication and validation
• `viewer.html`: interactive maze viewer, no build step
• `tests/test_pathfinding.py`: 11 algorithm and maze tests
• `tests/test_api.py`: 11 API, auth, and validation tests
• `ARCHITECTURE.md`, `PRD.md`, `SECURITY.md`: design and security docs
• `results/`: metrics.csv, qlearning.csv, maze images, comparison plots
• `LICENSE`: MIT license
