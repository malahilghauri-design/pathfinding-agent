"""Visualization logs: maze images with the found path, and comparison plots.

All figures are saved as PNG files under results/. No figure is shown
on screen, so the script works without a display. Figures use the
project palette: black background, deep red accent, light text.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

# Palette
BG = "#141416"
PANEL = "#101012"
TEXT = "#f2f2f2"
MUTED = "#a1a1a8"
GRID = "#2a2a2e"
RED = "#ef233c"
RED_DARK = "#c1121f"
WALL = "#3a3a40"
FREE = "#16161a"
DIJKSTRA = "#8e8e96"

# Colours: free cell dark, wall grey.
MAZE_CMAP = ListedColormap([FREE, WALL])


def _style_axes(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=10)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.xaxis.label.set_color(TEXT)
    ax.yaxis.label.set_color(TEXT)
    ax.title.set_color(TEXT)


def plot_maze_with_path(grid, path, title, filename):
    """Save a maze image with the path drawn on it. Returns the file path."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    size = len(grid)
    fig, ax = plt.subplots(figsize=(6, 6))
    fig.patch.set_facecolor(BG)
    ax.imshow(grid, cmap=MAZE_CMAP, vmin=0, vmax=1)
    if path:
        rows = [cell[0] for cell in path]
        cols = [cell[1] for cell in path]
        ax.plot(cols, rows, color=RED, linewidth=2)
    ax.scatter([0], [0], color="white", s=90, zorder=5, label="Start")
    ax.scatter([size - 1], [size - 1], color=RED_DARK, s=90, zorder=5,
               label="Goal")
    ax.set_title(title, color=TEXT, fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    legend = ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2)
    legend.get_frame().set_facecolor(BG)
    legend.get_frame().set_edgecolor(GRID)
    for text in legend.get_texts():
        text.set_color(TEXT)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    path_out = os.path.join(RESULTS_DIR, filename)
    fig.savefig(path_out, dpi=120, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    return path_out


def plot_comparison(rows, size, filename):
    """Save runtime and expanded-nodes vs density plots for one grid size.

    rows is the benchmark row list. One figure with two subplots.
    """
    os.makedirs(RESULTS_DIR, exist_ok=True)
    densities = sorted({row["density"] for row in rows if row["size"] == size})
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    fig.patch.set_facecolor(BG)
    for algo, marker, color in (("A*", "o", RED), ("Dijkstra", "s", DIJKSTRA)):
        runtimes = []
        expanded = []
        for density in densities:
            group = [r for r in rows if r["size"] == size
                     and r["density"] == density and r["algorithm"] == algo]
            runtimes.append(sum(r["runtime_ms"] for r in group) / len(group))
            expanded.append(sum(r["expanded"] for r in group) / len(group))
        axes[0].plot(densities, runtimes, marker=marker, color=color, label=algo)
        axes[1].plot(densities, expanded, marker=marker, color=color, label=algo)
    axes[0].set_title("Mean runtime vs obstacle density")
    axes[0].set_xlabel("Obstacle density")
    axes[0].set_ylabel("Runtime (ms)")
    axes[1].set_title("Mean expanded nodes vs obstacle density")
    axes[1].set_xlabel("Obstacle density")
    axes[1].set_ylabel("Expanded nodes")
    for ax in axes:
        _style_axes(ax)
        ax.grid(True, alpha=0.25, color=GRID)
        legend = ax.legend()
        legend.get_frame().set_facecolor(BG)
        legend.get_frame().set_edgecolor(GRID)
        for text in legend.get_texts():
            text.set_color(TEXT)
    fig.suptitle("A* vs Dijkstra on %dx%d mazes" % (size, size), color=TEXT)
    fig.tight_layout()
    path_out = os.path.join(RESULTS_DIR, filename)
    fig.savefig(path_out, dpi=120, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    return path_out
