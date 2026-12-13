# Reproducibility: Heuristic Graph Pathfinding Agent

- Python 3.12.3 on the measurement machine, 12 December 2026.
  Algorithms use only the standard library. Flask, matplotlib and
  pytest are pinned in `requirements.txt`.
- Benchmark: `python3 run.py` regenerates `results/metrics.csv`,
  `results/qlearning.csv`, maze images and comparison plots. Maze
  seeds are fixed in the benchmark code: 3 sizes, 4 densities, 5
  trials, retried until solvable. Each search is timed 5 times and
  the mean runtime is recorded.
- Aggregation: `python3 scripts/run_comparison.py` reads the
  committed CSV files and writes `results/comparison.json` and
  `results/comparison.png` without rerunning the benchmark.
- Q-learning scope: 2 mazes at density 0.20, 3,000 episodes each.
- Tests: `python3 -m pytest tests/ -q`, 22 passed on
  12 December 2026.
