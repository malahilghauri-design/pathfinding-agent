"""HTTP API for the pathfinding agent.

Endpoints:
    GET  /health     public liveness check
    POST /solve      read or admin key; A*, Dijkstra, or Q-learning
    POST /benchmark  admin key only; small bounded benchmark

Keys come from PATHFINDER_READ_KEY and PATHFINDER_ADMIN_KEY. The local
development defaults below are for local use only; set real keys in the
environment before exposing the service anywhere.

Run: python3 api.py   (binds 127.0.0.1:5002 by default)
"""

import hmac
import os
import time
from collections import defaultdict, deque

from flask import Flask, jsonify, request

from algorithms import a_star, dijkstra
from benchmark import maze_seed
from maze import generate_maze
from qlearning import QLearningAgent

MAX_GRID = 100          # explicit grid, each side
MAX_GENERATED = 50      # generated maze, each side
MAX_QLEARNING = 20      # Q-learning training stays fast
MIN_GRID = 2
MAX_DENSITY = 0.9
ALGORITHMS = {"astar", "dijkstra", "qlearning"}
SOLVE_FIELDS = {"algorithm", "grid", "size", "density", "seed",
                "start", "goal", "episodes"}
BENCH_FIELDS = {"sizes", "densities", "trials"}


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value):
    return (isinstance(value, (int, float))
            and not isinstance(value, bool) and value == value
            and abs(value) != float("inf"))


def _cell(value, size):
    if (not isinstance(value, list) or len(value) != 2
            or not all(_is_int(v) for v in value)):
        raise ValueError
    row, col = value
    if not (0 <= row < size and 0 <= col < size):
        raise ValueError
    return (row, col)


def _validate_grid(grid):
    if not isinstance(grid, list) or not MIN_GRID <= len(grid) <= MAX_GRID:
        raise ValueError
    size = len(grid)
    for row in grid:
        if not isinstance(row, list) or len(row) != size:
            raise ValueError
        if any(not _is_int(cell) or cell not in (0, 1) for cell in row):
            raise ValueError
    return grid, size


def _build_maze(body):
    """Return (grid, size) from an explicit grid or generation settings."""
    if "grid" in body:
        if {"size", "density", "seed"} & body.keys():
            raise ValueError
        return _validate_grid(body["grid"])
    size = body.get("size", 10)
    density = body.get("density", 0.2)
    seed = body.get("seed", 42)
    if not _is_int(size) or not MIN_GRID <= size <= MAX_GENERATED:
        raise ValueError
    if not _is_number(density) or not 0 <= density <= MAX_DENSITY:
        raise ValueError
    if not _is_int(seed) or not -2**31 <= seed < 2**31:
        raise ValueError
    # Compute guard: large dense mazes rarely generate as solvable.
    if size > 30 and density > 0.6:
        raise ValueError
    try:
        return generate_maze(size, float(density), seed), size
    except RuntimeError:
        raise ValueError from None


def create_app(read_key=None, admin_key=None, rate_limit=60):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 256 * 1024
    keys = {
        "read": read_key or os.environ.get("PATHFINDER_READ_KEY",
                                           "dev-read-key"),
        "admin": admin_key or os.environ.get("PATHFINDER_ADMIN_KEY",
                                             "dev-admin-key"),
    }
    hits = defaultdict(deque)

    def error(status, message):
        return jsonify(error=message), status

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; frame-ancestors 'none'")
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains")
        return response

    for status, message in ((400, "invalid request"),
                            (404, "not found"),
                            (405, "method not allowed"),
                            (413, "request too large"),
                            (500, "internal error")):
        app.register_error_handler(
            status, lambda _e, s=status, m=message: error(s, m))

    def role():
        supplied = request.headers.get("X-API-Key", "")
        if supplied and hmac.compare_digest(supplied, keys["admin"]):
            return "admin"
        if supplied and hmac.compare_digest(supplied, keys["read"]):
            return "read"
        return None

    def guard(admin_only=False):
        """Return an error response, or None when the request may proceed."""
        current = role()
        if current is None:
            return error(401, "unauthorized")
        if admin_only and current != "admin":
            return error(403, "forbidden")
        now = time.monotonic()
        window = hits[request.remote_addr or "unknown"]
        while window and window[0] <= now - 60:
            window.popleft()
        if len(window) >= rate_limit:
            response, status = error(429, "too many requests")
            response.headers["Retry-After"] = "60"
            return response, status
        window.append(now)
        return None

    def json_body(required=True):
        if not request.data:
            if required:
                raise ValueError
            return {}
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            raise ValueError
        return body

    @app.get("/health")
    def health():
        return jsonify(status="ok", service="pathfinder")

    @app.post("/solve")
    def solve():
        blocked = guard()
        if blocked:
            return blocked
        try:
            body = json_body()
            if not body.keys() <= SOLVE_FIELDS:
                raise ValueError
            algorithm = body.get("algorithm", "astar")
            if not isinstance(algorithm, str):
                raise ValueError
            algorithm = algorithm.lower().replace("_", "").replace("*", "")
            if algorithm not in ALGORITHMS:
                raise ValueError
            grid, size = _build_maze(body)
            start = _cell(body.get("start", [0, 0]), size)
            goal = _cell(body.get("goal", [size - 1, size - 1]), size)
            if start == goal or grid[start[0]][start[1]] == 1 \
                    or grid[goal[0]][goal[1]] == 1:
                raise ValueError
            if algorithm != "qlearning" and "episodes" in body:
                raise ValueError
            if algorithm == "qlearning":
                result = _solve_qlearning(body, grid, size, start, goal)
            else:
                func = a_star if algorithm == "astar" else dijkstra
                result = func(grid, start, goal)
                result = {
                    "success": result["success"],
                    "path": [list(cell) for cell in result["path"]],
                    "path_length": result["path_length"],
                    "expanded": result["expanded"],
                    "runtime_ms": round(result["runtime_ms"], 3),
                }
        except ValueError:
            return error(400, "invalid request")
        return jsonify(algorithm=algorithm, size=size,
                       start=list(start), goal=list(goal), grid=grid,
                       **result)

    def _solve_qlearning(body, grid, size, start, goal):
        # The agent's goal is the bottom-right corner by design.
        episodes = body.get("episodes", 2000)
        if size > MAX_QLEARNING or start != (0, 0) \
                or goal != (size - 1, size - 1):
            raise ValueError
        if not _is_int(episodes) or not 100 <= episodes <= 5000:
            raise ValueError
        agent = QLearningAgent(size, seed=42)
        started = time.perf_counter()
        train_successes = agent.train(grid, start, episodes=episodes)
        result = agent.greedy_path(grid, start)
        optimal = a_star(grid, start, goal)
        return {
            "success": result["success"],
            "path": [list(cell) for cell in result["path"]],
            "path_length": result["path_length"],
            "expanded": None,
            "episodes": episodes,
            "train_successes": train_successes,
            "optimal_path_length": optimal["path_length"]
            if optimal["success"] else None,
            "runtime_ms": round((time.perf_counter() - started) * 1000, 3),
        }

    @app.post("/benchmark")
    def benchmark():
        blocked = guard(admin_only=True)
        if blocked:
            return blocked
        try:
            body = json_body(required=False)
            if not body.keys() <= BENCH_FIELDS:
                raise ValueError
            sizes = body.get("sizes", [10, 20])
            densities = body.get("densities", [0.1, 0.3])
            trials = body.get("trials", 2)
            if not isinstance(sizes, list) or not 1 <= len(sizes) <= 3 \
                    or any(not _is_int(s) or not 3 <= s <= 30
                           for s in sizes):
                raise ValueError
            if not isinstance(densities, list) \
                    or not 1 <= len(densities) <= 4 \
                    or any(not _is_number(d) or not 0 <= d <= 0.6
                           for d in densities):
                raise ValueError
            if not _is_int(trials) or not 1 <= trials <= 3:
                raise ValueError
            if len(sizes) * len(densities) * trials * 2 > 48:
                raise ValueError
        except ValueError:
            return error(400, "invalid request")
        rows = []
        for size in sizes:
            for density in densities:
                for trial in range(1, trials + 1):
                    grid = generate_maze(
                        size, float(density),
                        maze_seed(size, float(density), trial))
                    goal = (size - 1, size - 1)
                    for name, func in (("astar", a_star),
                                       ("dijkstra", dijkstra)):
                        result = func(grid, (0, 0), goal)
                        rows.append({
                            "size": size, "density": density,
                            "trial": trial, "algorithm": name,
                            "success": result["success"],
                            "path_length": result["path_length"],
                            "expanded": result["expanded"],
                            "runtime_ms": round(result["runtime_ms"], 3),
                        })
        pairs = {}
        for row in rows:
            key = (row["size"], row["density"], row["trial"])
            pairs.setdefault(key, {})[row["algorithm"]] = row
        mismatches = sum(
            1 for pair in pairs.values()
            if pair["astar"]["path_length"] != pair["dijkstra"]["path_length"])
        fewer = sum(1 for pair in pairs.values()
                    if pair["astar"]["expanded"]
                    < pair["dijkstra"]["expanded"])
        return jsonify(runs=len(rows), paired_runs=len(pairs),
                       path_length_mismatches=mismatches,
                       astar_expanded_fewer=fewer, rows=rows)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=os.environ.get("PATHFINDER_HOST", "127.0.0.1"),
            port=int(os.environ.get("PATHFINDER_PORT", "5002")),
            debug=False)
