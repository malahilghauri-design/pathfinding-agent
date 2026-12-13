# Claims Ledger: Heuristic Graph Pathfinding Agent

Mazes are synthetic and generated solvable. Aggregation run
12 December 2026 from the committed benchmark files.

| Claim | Evidence | Status |
| --- | --- | --- |
| A* success 60/60, mean expanded nodes 225.6 | `results/comparison.json`, `results/metrics.csv` | supported |
| Dijkstra success 60/60, mean expanded nodes 332.4 | `results/comparison.json`, `results/metrics.csv` | supported |
| Path lengths agree on 60/60 paired mazes | `results/comparison.json` | supported |
| A* expands fewer nodes on 58/60 mazes, mean reduction 28.67% | `results/comparison.json` | supported |
| Q-learning greedy path optimal on 2 of 2 mazes after 3,000 episodes | `results/qlearning.csv`, `results/comparison.json` | supported at that scope |
| Test suite passes 22 tests | local run 12 December 2026 | supported |
| Performance on real maps or weighted terrain | no such test measured | not claimed |
