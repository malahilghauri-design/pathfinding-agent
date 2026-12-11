"""Benchmark runner: A* vs Dijkstra across maze sizes and densities.

Every maze is generated from a fixed seed, so the whole experiment is
reproducible. Results are written to results/metrics.csv, one row per run.
"""

import csv
import os
import time

from algorithms import a_star, dijkstra
from maze import generate_maze
from qlearning import QLearningAgent

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

SIZES = (10, 20, 30)
DENSITIES = (0.10, 0.20, 0.30, 0.40)
TRIALS = (1, 2, 3, 4, 5)

# Each search is timed this many times and the mean is reported, because
# single runs are sub-millisecond and noisy on a shared machine.
TIMING_REPEATS = 5

# Q-learning runs on these (size, density, seed) settings only, because
# training is much slower than exact search.
QLEARNING_SETTINGS = [(10, 0.20, 202001), (20, 0.20, 402001)]
QLEARNING_EPISODES = 3000


def maze_seed(size, density, trial):
    """Deterministic seed for one maze, built from its settings."""
    return size * 10000 + int(density * 100) * 100 + trial


def run_benchmark():
    """Run A* and Dijkstra on every maze. Returns the list of result rows."""
    rows = []
    for size in SIZES:
        for density in DENSITIES:
            for trial in TRIALS:
                seed = maze_seed(size, density, trial)
                grid = generate_maze(size, density, seed)
                start = (0, 0)
                goal = (size - 1, size - 1)
                for name, func in (("A*", a_star), ("Dijkstra", dijkstra)):
                    # Time the same search several times and keep the mean,
                    # so the reported runtime is not one noisy measurement.
                    runtimes = []
                    result = None
                    for _rep in range(TIMING_REPEATS):
                        result = func(grid, start, goal)
                        runtimes.append(result["runtime_ms"])
                    rows.append({
                        "size": size,
                        "density": density,
                        "trial": trial,
                        "algorithm": name,
                        "success": int(result["success"]),
                        "path_length": result["path_length"],
                        "expanded": result["expanded"],
                        "runtime_ms": round(sum(runtimes) / len(runtimes), 3),
                    })
    return rows


def run_qlearning():
    """Train and evaluate the Q-learning agent. Returns a list of rows."""
    rows = []
    for size, density, seed in QLEARNING_SETTINGS:
        grid = generate_maze(size, density, seed)
        start = (0, 0)
        goal = (size - 1, size - 1)
        agent = QLearningAgent(size, seed=seed)
        started = time.perf_counter()
        train_successes = agent.train(grid, start, episodes=QLEARNING_EPISODES)
        train_time_ms = (time.perf_counter() - started) * 1000
        result = agent.greedy_path(grid, start)
        optimal = a_star(grid, start, goal)
        rows.append({
            "size": size,
            "density": density,
            "episodes": QLEARNING_EPISODES,
            "train_successes": train_successes,
            "train_time_ms": round(train_time_ms, 1),
            "success": int(result["success"]),
            "path_length": result["path_length"],
            "optimal_length": optimal["path_length"],
        })
    return rows


def write_csv(rows, filename):
    """Write a list of dict rows to results/<filename>."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, filename)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path
