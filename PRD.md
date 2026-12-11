# Product Requirements

## Problem

Grid pathfinding is a core building block for game agents, warehouse
robots, and route planning on maps. Two questions matter in practice.
How much work does a good heuristic save over uninformed search, and
how close does a learning agent get to the exact answer? This project
answers both with measured numbers instead of claims, and exposes the
algorithms through a small authenticated API so other programs can use
them without importing the code.

## Users

1. Students learning search algorithms, who can read the from-scratch
   implementations, run the benchmark, and watch the search animate in
   the browser viewer.
2. Developers who need a path on a grid and want a simple HTTP call
   with a documented contract.
3. Reviewers checking that the reported numbers are real, who can
   rerun the seeded benchmark and the test suite and get the same
   results.

## Requirements

1. A* Search and Dijkstra's algorithm implemented from scratch, with
   no pathfinding library, returning path, path length, expanded node
   count, and runtime.
2. Seeded, reproducible maze generation across sizes and obstacle
   densities, with a solvability guarantee.
3. A tabular Q-learning agent trained from scratch, evaluated against
   the optimal path.
4. A benchmark that pairs every A* run with a Dijkstra run on the same
   maze, so optimality is verified rather than assumed.
5. An HTTP API with a public health endpoint, an authenticated solve
   endpoint, and an admin only benchmark endpoint.
6. API key authentication with read and admin roles, keys supplied
   through environment variables.
7. Input validation with strict size, density, and type limits, rate
   limiting, and generic error responses.
8. An interactive browser viewer that needs no server.
9. Tests covering the algorithms, maze generation, Q-learning, and the
   API surface including auth and validation failures.

## Benchmark results

The full benchmark is 120 runs: three sizes (10x10, 20x20, 30x30),
four obstacle densities (0.10 to 0.40), five seeded trials per
setting, both exact algorithms on every maze. The honest headline
results are these.

1. A* matched Dijkstra's path length in all 60 paired runs, with zero
   mismatches, so A* was optimal on every maze tested.
2. A* expanded fewer nodes than Dijkstra in all 24 settings. On 30x30
   at 0.30 density the means were 238.6 nodes against 592.8, about a
   60 percent reduction.
3. Q-learning, after 3,000 training episodes, matched the optimal path
   on both mazes it was tested on: 18 steps on 10x10 and 38 steps on
   20x20, both at 0.20 density. Training took far longer than exact
   search, about 429 milliseconds on 20x20 against roughly 1
   millisecond for A*.

Success is 1.00 by construction because the generator retries until a
maze is solvable. Runtime is sub-millisecond and noisy on a shared
machine, so expanded nodes is the stable efficiency measure. Full
tables are in the README and raw rows in `results/metrics.csv` and
`results/qlearning.csv`.

## Limitations

1. Movement is 4-directional with uniform cost. There is no diagonal
   movement and no weighted terrain.
2. Mazes are random grids, not real maps, and every generated maze is
   solvable by construction, which flatters the success rate.
3. Q-learning was benchmarked on two settings only, carries no
   optimality guarantee, and its goal is fixed at the bottom-right
   corner.
4. Five trials per setting is a small sample. More trials would
   tighten the means.
5. The API rate limiter is in-memory and per process, so it resets on
   restart and does not coordinate across multiple server processes.
6. API keys are shared secrets, not per user credentials. Anyone with
   the admin key can run benchmarks within the built-in bounds.
