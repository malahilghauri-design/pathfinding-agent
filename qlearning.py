"""Tabular Q-learning agent for grid mazes, written from scratch.

The agent learns a table Q[state][action] by trial and error. Rewards:
step costs -1, bumping into a wall costs -10, reaching the goal pays +100.
After training, the greedy policy (always pick the best known action)
is rolled out from the start and its path is reported.

Q-learning does not guarantee the shortest path. It is included to show
how a learning agent compares with the exact search algorithms.
"""

import random

from maze import DIRECTIONS

# Action index -> (row change, column change)
ACTIONS = DIRECTIONS


class QLearningAgent:
    def __init__(self, size, alpha=0.1, gamma=0.95, epsilon=1.0,
                 epsilon_min=0.05, epsilon_decay=0.995, seed=0):
        self.size = size
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.rng = random.Random(seed)
        # Q-table: one list of 4 action values per cell.
        self.q = {}
        for r in range(size):
            for c in range(size):
                self.q[(r, c)] = [0.0, 0.0, 0.0, 0.0]

    def _choose_action(self, state):
        """Epsilon-greedy: explore randomly, otherwise take the best action."""
        if self.rng.random() < self.epsilon:
            return self.rng.randrange(4)
        values = self.q[state]
        best = max(values)
        # Break ties randomly so the agent does not always favour one direction.
        candidates = [a for a, v in enumerate(values) if v == best]
        return self.rng.choice(candidates)

    def _step(self, grid, state, action):
        """Take one step. Returns (next_state, reward, reached_goal)."""
        dr, dc = ACTIONS[action]
        r, c = state[0] + dr, state[1] + dc
        goal = (self.size - 1, self.size - 1)
        if not (0 <= r < self.size and 0 <= c < self.size):
            return state, -10, False
        if grid[r][c] == 1:
            return state, -10, False
        if (r, c) == goal:
            return (r, c), 100, True
        return (r, c), -1, False

    def train(self, grid, start, episodes=3000, max_steps=500):
        """Train on the maze. Returns the number of episodes that reached the goal."""
        goal = (self.size - 1, self.size - 1)
        successes = 0
        for _ep in range(episodes):
            state = start
            for _step_no in range(max_steps):
                action = self._choose_action(state)
                next_state, reward, done = self._step(grid, state, action)
                best_next = max(self.q[next_state]) if not done else 0.0
                old = self.q[state][action]
                self.q[state][action] = old + self.alpha * (
                    reward + self.gamma * best_next - old
                )
                state = next_state
                if done:
                    successes += 1
                    break
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
        return successes

    def greedy_path(self, grid, start, max_steps=500):
        """Roll out the greedy policy from the start. Returns a result dict."""
        goal = (self.size - 1, self.size - 1)
        state = start
        path = [state]
        seen = {state}
        for _step_no in range(max_steps):
            values = self.q[state]
            best = max(values)
            candidates = [a for a, v in enumerate(values) if v == best]
            action = candidates[0]
            next_state, _reward, done = self._step(grid, state, action)
            if next_state == state and not done:
                # Greedy action runs into a wall: the policy is stuck.
                return {"success": False, "path": path,
                        "path_length": len(path) - 1}
            if next_state in seen and not done:
                # Loop detected: the greedy policy cannot finish.
                return {"success": False, "path": path,
                        "path_length": len(path) - 1}
            seen.add(next_state)
            path.append(next_state)
            state = next_state
            if done:
                return {"success": True, "path": path,
                        "path_length": len(path) - 1}
        return {"success": False, "path": path, "path_length": len(path) - 1}
