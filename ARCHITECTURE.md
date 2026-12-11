# Architecture

## Overview

The project has three layers. The core layer is pure Python with no
third party imports: maze generation, exact search, and tabular
Q-learning. The experiment layer runs the benchmark and draws figures.
The service layer is a small Flask application that exposes the core
over HTTP with authentication, authorization, and input validation.
The browser viewer is a single static HTML file and talks to nothing.

## Core layer

`maze.py` owns the grid model. A maze is a square list of lists where
0 is a free cell and 1 is a wall. It provides 4-directional neighbours,
Manhattan distance, a breadth-first solvability check, and seeded maze
generation that retries until the maze is solvable, so every generated
maze has at least one path from the top-left corner to the
bottom-right corner.

`algorithms.py` implements A* Search and Dijkstra's algorithm from
scratch on a heap priority queue. Both return the same result shape:
success flag, path, path length in steps, expanded node count, runtime
in milliseconds, and optionally the expansion order for tracing. A*
orders the queue by cost so far plus Manhattan distance to the goal.
Dijkstra orders by cost so far only. Manhattan distance never
overestimates the true cost on a 4-directional unit cost grid, so A*
stays optimal while expanding fewer nodes.

`qlearning.py` is a tabular Q-learning agent. The Q-table holds four
action values per cell. Rewards are -1 per step, -10 for bumping into
a wall, and +100 for reaching the goal, which is the bottom-right
corner by design. Training is epsilon-greedy with decaying epsilon.
The greedy policy is then rolled out with loop and stuck detection,
because a learned policy carries no optimality guarantee.

## Experiment layer

`benchmark.py` runs both exact algorithms on seeded mazes across three
sizes and four obstacle densities, five trials per setting, timing
each search five times and reporting the mean. That is the 120-run
benchmark saved in `results/metrics.csv`. It also trains Q-learning on
two settings and writes `results/qlearning.csv`. `visualize.py` draws
the maze images and comparison plots with matplotlib, the only third
party dependency of the experiment layer. `run.py` runs the whole
experiment end to end. The API never rewrites these result files.

## Service layer

`api.py` is a Flask application built by a `create_app` factory, which
keeps tests isolated and lets keys and limits be injected. It exposes
three endpoints.

1. `GET /health` is public and returns a small status object.
2. `POST /solve` needs a read or admin key. The caller either sends an
   explicit grid or generation settings (size, density, seed). The
   algorithm field accepts `astar`, `dijkstra`, or `qlearning`. The
   response carries the path, path length, expanded count, runtime,
   and the grid that was solved. Q-learning trains on the given maze
   and returns its greedy path next to the optimal path length from
   A*, so the learning result is always shown against ground truth.
3. `POST /benchmark` needs the admin key. It runs a small bounded
   benchmark, at most 48 runs, and returns per run rows plus the count
   of path length mismatches and the count of pairs where A* expanded
   fewer nodes. It does not run the full 120-run benchmark and writes
   nothing to disk.

## Auth design

Two API keys exist, read and admin, supplied through the
`PATHFINDER_READ_KEY` and `PATHFINDER_ADMIN_KEY` environment variables
and sent by clients in the `X-API-Key` header. Local development
defaults exist so the service runs out of the box on a laptop; they are
documented as local only and must be replaced through the environment
before the service is exposed anywhere. Keys are compared with
`hmac.compare_digest`, so comparison time does not leak how much of a
guessed key was correct. A missing or wrong key returns a generic 401.
The read role can solve mazes. The admin role can also run benchmarks.
A read key on the benchmark endpoint returns 403. There are no user
accounts, sessions, or cookies, which keeps the surface small.

## Validation design

Every request body passes a validation firewall before any algorithm
runs. Unknown fields are rejected. Types are checked strictly, and
booleans are not accepted where integers are expected. Explicit grids
are capped at 100 by 100, must be square, and may contain only 0 and 1.
Generated mazes are capped at 50 by 50 with density between 0 and 0.9,
plus a compute guard that rejects large dense mazes whose generation
would retry for a long time. Q-learning is capped at 20 by 20 and
5,000 episodes so training stays fast. Start and goal must be inside
the grid, off walls, and different from each other. The algorithm name
is checked against a whitelist. Malformed JSON and wrong types return
a generic 400 with no stack trace and no internal detail. Bodies over
256 KB are rejected with 413. Authenticated endpoints are rate limited
per client address with a simple in-memory sliding window, 60 requests
per minute by default, returning 429 with a Retry-After header.

## Response hardening

Every response carries security headers: `X-Content-Type-Options:
nosniff`, `X-Frame-Options: DENY`, `Cache-Control: no-store`,
`Referrer-Policy: no-referrer`, a content security policy of
`default-src 'none'` with framing denied, and strict transport
security. Error responses are small generic JSON objects. The server
binds to 127.0.0.1 by default, runs with debug mode off, and takes its
host and port from the environment.

## Data flow

A solve request flows through authentication, rate limiting, and
validation, then into the same core functions the benchmark and tests
use. There is one implementation of each algorithm, so API results and
benchmark results cannot drift apart. Nothing is persisted by the API.
