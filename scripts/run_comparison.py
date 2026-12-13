"""Aggregate the paired pathfinding benchmark into one comparison.

Reads results/metrics.csv (60 mazes, each solved by A* and by
Dijkstra, sizes 10, 20 and 30, densities 0.10 to 0.40, 5 trials per
setting) and results/qlearning.csv (2 mazes, 3,000 episodes each).
Mazes are synthetic and generated solvable, so success is 1.00 by
construction. Writes results/comparison.json and
results/comparison.png. Run: python3 scripts/run_comparison.py
"""
import csv
import json
import os
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with open(os.path.join(ROOT, "results", "metrics.csv")) as f:
        rows = list(csv.DictReader(f))
    pairs = {}
    for row in rows:
        key = (row["size"], row["density"], row["trial"])
        pairs.setdefault(key, {})[row["algorithm"]] = row
    conditions = []
    for algorithm in ["A*", "Dijkstra"]:
        own = [r for r in rows if r["algorithm"] == algorithm]
        conditions.append({
            "condition": algorithm, "mazes": len(own),
            "success_rate": round(statistics.mean(
                int(r["success"]) for r in own), 4),
            "mean_path_length": round(statistics.mean(
                float(r["path_length"]) for r in own), 2),
            "mean_expanded_nodes": round(statistics.mean(
                float(r["expanded"]) for r in own), 1),
            "mean_runtime_ms": round(statistics.mean(
                float(r["runtime_ms"]) for r in own), 3),
        })
    reductions = [1 - float(v["A*"]["expanded"]) /
                  float(v["Dijkstra"]["expanded"])
                  for v in pairs.values()]
    with open(os.path.join(ROOT, "results", "qlearning.csv")) as f:
        q_rows = list(csv.DictReader(f))
    result = {
        "scope": "60 synthetic solvable mazes paired across A* and "
                 "Dijkstra, plus Q-learning on 2 mazes",
        "conditions": conditions,
        "paired_mazes": len(pairs),
        "path_length_agreement": sum(
            1 for v in pairs.values()
            if v["A*"]["path_length"] == v["Dijkstra"]["path_length"]),
        "astar_fewer_expanded": sum(
            1 for v in pairs.values()
            if float(v["A*"]["expanded"]) <
            float(v["Dijkstra"]["expanded"])),
        "mean_expanded_reduction": round(statistics.mean(reductions), 4),
        "qlearning": [{
            "size": int(r["size"]), "density": float(r["density"]),
            "episodes": int(r["episodes"]),
            "train_successes": int(r["train_successes"]),
            "success": int(r["success"]),
            "path_length": int(r["path_length"]),
            "optimal_length": int(r["optimal_length"]),
        } for r in q_rows],
    }
    with open(os.path.join(ROOT, "results", "comparison.json"), "w") as f:
        json.dump(result, f, indent=2)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar([c["condition"] for c in conditions],
           [c["mean_expanded_nodes"] for c in conditions])
    ax.set_ylabel("Mean expanded nodes over 60 mazes")
    ax.set_title("A* vs Dijkstra on the same 60 synthetic mazes")
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "results", "comparison.png"), dpi=150)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
