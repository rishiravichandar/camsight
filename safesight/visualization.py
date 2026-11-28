import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

def draw_floorplan(scenario, result=None, fov=90, max_range=7, compact=False):
    grid = scenario["grid"]
    rows, cols = grid.shape
    counts = result["coverage_count"] if result else np.zeros_like(grid, dtype=int)

    # Display codes: 0 empty, 1 wall, 2 critical, 3 restricted,
    # 4 covered, 5 overlap, 6 camera.
    display = np.zeros_like(grid, dtype=int)
    display[grid == 1] = 1
    display[grid == 2] = 2
    display[grid == 3] = 3

    if result:
        display[(counts > 0) & (grid == 0)] = 4
        display[(counts > 1) & (grid == 0)] = 5
        for r, c, _ in result["placements"]:
            display[r, c] = 6

    colors = [
        "#ffffff",  # empty
        "#475569",  # wall
        "#f59e0b",  # critical
        "#fbcfe8",  # restricted
        "#86efac",  # covered
        "#fde047",  # overlap
        "#2563eb",  # camera
    ]
    cmap = ListedColormap(colors)

    fig, ax = plt.subplots(figsize=(10 if not compact else 4.6, 7 if not compact else 3.7))
    ax.imshow(display, cmap=cmap, vmin=0, vmax=6, interpolation="nearest")
    ax.set_xticks(np.arange(-0.5, cols, 1))
    ax.set_yticks(np.arange(-0.5, rows, 1))
    ax.grid(color="#cbd5e1", linewidth=0.45)
    ax.set_xlim(-0.5, cols - 0.5)
    ax.set_ylim(rows - 0.5, -0.5)
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    ax.tick_params(length=0)

    # Candidate mounting points shown as small hollow circles before optimization.
    if not result:
        cr = [p[1] for p in scenario["candidates"]]
        rr = [p[0] for p in scenario["candidates"]]
        ax.scatter(cr, rr, s=42, facecolors="none", edgecolors="#2563eb",
                   linewidths=1.5, label="Candidate camera point")
    else:
        for idx, (r, c, direction) in enumerate(result["placements"], start=1):
            dx = 0.38 * np.cos(np.deg2rad(direction))
            dy = -0.38 * np.sin(np.deg2rad(direction))
            ax.annotate("", xy=(c + dx, r + dy), xytext=(c, r),
                        arrowprops=dict(arrowstyle="->", color="white", lw=2))
            ax.text(c, r, str(idx), color="white", ha="center", va="center",
                    fontsize=8, fontweight="bold")

    ax.set_title(
        "Floor plan preview" if not result else f"Optimized camera coverage · {result['algorithm']}",
        fontsize=13 if not compact else 10, color="#1e293b", pad=10
    )
    if not compact:
        legend = [
            Patch(facecolor=colors[0], edgecolor="#cbd5e1", label="Uncovered walkable area"),
            Patch(facecolor=colors[1], label="Wall"),
            Patch(facecolor=colors[2], label="Critical area"),
            Patch(facecolor=colors[3], label="Restricted area"),
            Patch(facecolor=colors[4], label="Covered area"),
            Patch(facecolor=colors[5], label="Unnecessary overlap"),
            Patch(facecolor=colors[6], label="Camera"),
        ]
        ax.legend(handles=legend, loc="upper center", bbox_to_anchor=(0.5, -0.06),
                  ncol=4, frameon=False, fontsize=8)
    fig.tight_layout()
    return fig
