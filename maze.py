"""Grid maze generation for the pathfinding agent project.

A maze is a 2D list of 0 (free cell) and 1 (wall). The start cell is the
top-left corner (0, 0) and the goal cell is the bottom-right corner.
"""

import random
from collections import deque

FREE = 0
WALL = 1

# Four movement directions: up, down, left, right.
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def neighbours(grid, cell):
    """Return the free neighbour cells of a cell (4-directional)."""
    size = len(grid)
    row, col = cell
    result = []
    for dr, dc in DIRECTIONS:
        r, c = row + dr, col + dc
        if 0 <= r < size and 0 <= c < size and grid[r][c] == FREE:
            result.append((r, c))
    return result


def manhattan(a, b):
    """Manhattan distance between two cells. Used as the A* heuristic."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def is_solvable(grid, start, goal):
    """Breadth-first search check: is there any path from start to goal?"""
    seen = {start}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        if cell == goal:
            return True
        for nxt in neighbours(grid, cell):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return False


def generate_maze(size, obstacle_density, seed):
    """Generate a solvable maze with the given size and obstacle density.

    The density is the fraction of cells (other than start and goal) that
    become walls. The generator retries until the maze is solvable, so
    every returned maze has at least one path from start to goal. The
    same seed always produces the same maze.
    """
    rng = random.Random(seed)
    start = (0, 0)
    goal = (size - 1, size - 1)
    for _attempt in range(1000):
        grid = [[FREE for _ in range(size)] for _ in range(size)]
        for r in range(size):
            for c in range(size):
                if (r, c) in (start, goal):
                    continue
                if rng.random() < obstacle_density:
                    grid[r][c] = WALL
        if is_solvable(grid, start, goal):
            return grid
    raise RuntimeError("could not generate a solvable maze")


def count_walls(grid):
    """Count the wall cells in a maze."""
    return sum(cell == WALL for row in grid for cell in row)
