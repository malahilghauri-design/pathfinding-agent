"""Run the full experiment: benchmark, Q-learning, and visualizations.

Usage: python3 run.py

Outputs (all under results/):
    metrics.csv          one row per A*/Dijkstra run
    qlearning.csv        Q-learning training and greedy rollout results
    maze_20_densityXX.png  20x20 maze with the A* path, one per density
    comparison_SIZExSIZE.png  runtime and expanded nodes vs density
"""

import os
import statistics

from algorithms import a_star
from benchmark import (DENSITIES, SIZES, TRIALS, maze_seed, run_benchmark,
                       run_qlearning, write_csv)
from maze import generate_maze
from visualize import plot_comparison, plot_maze_with_path

HERE = os.path.dirname(os.path.abspath(__file__))


def verify_optimality(rows):
    """Check that A* and Dijkstra return the same path length everywhere.

    Both algorithms are exact, so on the same maze they must agree.
    Any disagreement would mean a bug in one of them.
    """
    pairs = 0
    mismatches = 0
    for size in SIZES:
        for density in DENSITIES:
            for trial in TRIALS:
                a = [r for r in rows if r["size"] == size
                     and r["density"] == density and r["trial"] == trial
                     and r["algorithm"] == "A*"][0]
                d = [r for r in rows if r["size"] == size
                     and r["density"] == density and r["trial"] == trial
                     and r["algorithm"] == "Dijkstra"][0]
                pairs += 1
                if a["path_length"] != d["path_length"]:
                    mismatches += 1
    print("Optimality check: %d paired runs, %d mismatches" % (pairs, mismatches))
    return mismatches


def summarize(rows):
    """Print a mean-metrics table, one line per size, density and algorithm."""
    print("A* vs Dijkstra: mean over %d mazes per setting" % len(TRIALS))
    header = "%-6s %-8s %-9s %-9s %-12s %-13s %-9s" % (
        "Size", "Density", "Algorithm", "Success", "Path length",
        "Runtime (ms)", "Expanded")
    print(header)
    print("-" * len(header))
    for size in SIZES:
        for density in DENSITIES:
            for algo in ("A*", "Dijkstra"):
                group = [r for r in rows if r["size"] == size
                         and r["density"] == density
                         and r["algorithm"] == algo]
                success = sum(r["success"] for r in group) / len(group)
                path_len = statistics.mean(r["path_length"] for r in group)
                runtime = statistics.mean(r["runtime_ms"] for r in group)
                expanded = statistics.mean(r["expanded"] for r in group)
                print("%-6d %-8.2f %-9s %-9.2f %-12.1f %-13.2f %-9.1f" % (
                    size, density, algo, success, path_len, runtime, expanded))


def main():
    print("Running benchmark: %d sizes x %d densities x %d trials x 2 algorithms"
          % (len(SIZES), len(DENSITIES), len(TRIALS)))
    rows = run_benchmark()
    csv_path = write_csv(rows, "metrics.csv")
    print("Wrote %s (%d rows)" % (csv_path, len(rows)))
    mismatches = verify_optimality(rows)
    if mismatches:
        print("WARNING: A* and Dijkstra disagreed on %d mazes" % mismatches)
    summarize(rows)

    print("\nRunning Q-learning (this takes longer than exact search)...")
    q_rows = run_qlearning()
    q_csv = write_csv(q_rows, "qlearning.csv")
    print("Wrote %s" % q_csv)
    for row in q_rows:
        print("Q-learning %dx%d density %.2f: trained %d episodes "
              "(%d reached the goal, %.1f ms), greedy rollout success=%d, "
              "path length %d vs optimal %d" % (
                  row["size"], row["size"], row["density"], row["episodes"],
                  row["train_successes"], row["train_time_ms"],
                  row["success"], row["path_length"], row["optimal_length"]))

    print("\nGenerating maze images (20x20, trial 1, A* path)...")
    for density in DENSITIES:
        seed = maze_seed(20, density, 1)
        grid = generate_maze(20, density, seed)
        result = a_star(grid, (0, 0), (19, 19))
        filename = "maze_20_density%02d.png" % int(density * 100)
        title = "20x20 maze, density %.2f, A* path length %d" % (
            density, result["path_length"])
        out = plot_maze_with_path(grid, result["path"], title, filename)
        print("Wrote %s" % out)

    print("\nGenerating comparison plots...")
    for size in SIZES:
        filename = "comparison_%dx%d.png" % (size, size)
        out = plot_comparison(rows, size, filename)
        print("Wrote %s" % out)

    print("\nDone. All results are in %s" % os.path.join(HERE, "results"))


if __name__ == "__main__":
    main()
