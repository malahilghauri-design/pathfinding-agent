"""Tests for the pathfinding agent project.

Run from the project folder: python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms import a_star, dijkstra
from maze import count_walls, generate_maze, is_solvable
from qlearning import QLearningAgent


class TestSmallKnownMaze(unittest.TestCase):
    def test_a_star_finds_optimal_path(self):
        # 5x5 maze with a vertical wall that forces a detour.
        # The shortest path from (0,0) to (4,4) is 8 steps.
        grid = [
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0],
        ]
        result = a_star(grid, (0, 0), (4, 4))
        self.assertTrue(result["success"])
        self.assertEqual(result["path_length"], 8)
        self.assertEqual(result["path"][0], (0, 0))
        self.assertEqual(result["path"][-1], (4, 4))

    def test_dijkstra_matches_a_star_length(self):
        grid = [
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0],
        ]
        a = a_star(grid, (0, 0), (4, 4))
        d = dijkstra(grid, (0, 0), (4, 4))
        self.assertEqual(a["path_length"], d["path_length"])

    def test_no_path_returns_failure(self):
        # A full wall row with no gap: goal is unreachable.
        grid = [
            [0, 0, 0],
            [1, 1, 1],
            [0, 0, 0],
        ]
        self.assertFalse(a_star(grid, (0, 0), (2, 2))["success"])
        self.assertFalse(dijkstra(grid, (0, 0), (2, 2))["success"])


class TestRandomMazes(unittest.TestCase):
    def test_dijkstra_matches_a_star_on_random_mazes(self):
        for size, density, seed in [(10, 0.20, 100201), (20, 0.30, 200302),
                                    (30, 0.10, 300103)]:
            grid = generate_maze(size, density, seed)
            start = (0, 0)
            goal = (size - 1, size - 1)
            a = a_star(grid, start, goal)
            d = dijkstra(grid, start, goal)
            self.assertTrue(a["success"])
            self.assertTrue(d["success"])
            self.assertEqual(a["path_length"], d["path_length"])

    def test_a_star_expands_fewer_nodes_than_dijkstra(self):
        # A* aims at the goal, so it should never explore more nodes
        # than Dijkstra on the same maze.
        grid = generate_maze(20, 0.20, 200201)
        a = a_star(grid, (0, 0), (19, 19))
        d = dijkstra(grid, (0, 0), (19, 19))
        self.assertLessEqual(a["expanded"], d["expanded"])

    def test_trace_records_expansion_order(self):
        grid = generate_maze(10, 0.20, 100201)
        result = a_star(grid, (0, 0), (9, 9), trace=True)
        self.assertTrue(result["success"])
        self.assertEqual(len(result["expanded_order"]), result["expanded"])
        self.assertEqual(result["expanded_order"][0], (0, 0))
        self.assertEqual(result["expanded_order"][-1], (9, 9))


class TestMazeGeneration(unittest.TestCase):
    def test_generated_mazes_are_solvable(self):
        for size, density, seed in [(10, 0.40, 100401), (20, 0.30, 200301),
                                    (30, 0.20, 300201)]:
            grid = generate_maze(size, density, seed)
            self.assertTrue(is_solvable(grid, (0, 0), (size - 1, size - 1)))

    def test_start_and_goal_are_free(self):
        grid = generate_maze(20, 0.30, 200301)
        self.assertEqual(grid[0][0], 0)
        self.assertEqual(grid[19][19], 0)

    def test_same_seed_gives_same_maze(self):
        a = generate_maze(20, 0.20, 200201)
        b = generate_maze(20, 0.20, 200201)
        self.assertEqual(a, b)

    def test_wall_count_matches_density(self):
        grid = generate_maze(20, 0.20, 200201)
        walls = count_walls(grid)
        # 398 placeable cells (400 minus start and goal); 20% is about 80.
        self.assertTrue(50 <= walls <= 110, "walls=%d" % walls)


class TestQLearning(unittest.TestCase):
    def test_qlearning_solves_open_maze(self):
        size = 5
        grid = [[0] * size for _ in range(size)]
        agent = QLearningAgent(size, seed=42)
        agent.train(grid, (0, 0), episodes=2000)
        result = agent.greedy_path(grid, (0, 0))
        self.assertTrue(result["success"])
        self.assertEqual(result["path_length"], 8)


if __name__ == "__main__":
    unittest.main()
