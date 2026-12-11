"""Pathfinding algorithms written from scratch: A* Search and Dijkstra.

Both use a heap priority queue from the standard library. No pathfinding
libraries are used. Movement cost is 1 per step, in four directions.

Each function returns a dict with:
    success        True if a path from start to goal was found
    path           list of cells from start to goal (empty if no path)
    path_length    number of steps in the path (0 if no path)
    expanded       number of nodes removed from the queue (nodes explored)
    runtime_ms     wall-clock time of the search in milliseconds
    expanded_order list of cells in the order they were expanded
                   (only included when trace=True)
"""

import heapq
import time

from maze import manhattan, neighbours


def _reconstruct_path(came_from, current):
    """Follow the came_from links back from the goal to the start."""
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def _empty_result(expanded, expanded_order, started):
    return {
        "success": False,
        "path": [],
        "path_length": 0,
        "expanded": expanded,
        "expanded_order": expanded_order,
        "runtime_ms": (time.perf_counter() - started) * 1000,
    }


def a_star(grid, start, goal, trace=False):
    """A* Search with the Manhattan distance heuristic."""
    started = time.perf_counter()
    open_heap = [(manhattan(start, goal), 0, start)]
    came_from = {}
    cost_so_far = {start: 0}
    expanded = 0
    expanded_order = []

    while open_heap:
        _f, _g, current = heapq.heappop(open_heap)
        expanded += 1
        if trace:
            expanded_order.append(current)
        if current == goal:
            path = _reconstruct_path(came_from, current)
            return {
                "success": True,
                "path": path,
                "path_length": len(path) - 1,
                "expanded": expanded,
                "expanded_order": expanded_order,
                "runtime_ms": (time.perf_counter() - started) * 1000,
            }
        for nxt in neighbours(grid, current):
            new_cost = cost_so_far[current] + 1
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                came_from[nxt] = current
                priority = new_cost + manhattan(nxt, goal)
                heapq.heappush(open_heap, (priority, new_cost, nxt))

    return _empty_result(expanded, expanded_order, started)


def dijkstra(grid, start, goal, trace=False):
    """Dijkstra's algorithm: same search as A* but with no heuristic.

    The priority is only the cost from the start, so Dijkstra explores
    in every direction equally instead of aiming at the goal.
    """
    started = time.perf_counter()
    open_heap = [(0, start)]
    came_from = {}
    cost_so_far = {start: 0}
    expanded = 0
    expanded_order = []

    while open_heap:
        _cost, current = heapq.heappop(open_heap)
        expanded += 1
        if trace:
            expanded_order.append(current)
        if current == goal:
            path = _reconstruct_path(came_from, current)
            return {
                "success": True,
                "path": path,
                "path_length": len(path) - 1,
                "expanded": expanded,
                "expanded_order": expanded_order,
                "runtime_ms": (time.perf_counter() - started) * 1000,
            }
        for nxt in neighbours(grid, current):
            new_cost = cost_so_far[current] + 1
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                came_from[nxt] = current
                heapq.heappush(open_heap, (new_cost, nxt))

    return _empty_result(expanded, expanded_order, started)
