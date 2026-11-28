import numpy as np
from .visibility import camera_visibility

def evaluate(placements, scenario, fov=90, max_range=7):
    grid = scenario["grid"]
    valid_mask = (grid == 0) | (grid == 2)
    critical_mask = grid == 2
    weights = np.where(critical_mask, 5.0, 1.0)
    total_weight = float(weights[valid_mask].sum())

    coverage_count = np.zeros(grid.shape, dtype=int)
    for row, col, direction in placements:
        mask = camera_visibility(
            grid, (row, col), direction, fov=fov, max_range=max_range
        )
        coverage_count += mask.astype(int)

    covered = (coverage_count > 0) & valid_mask
    covered_weight = float(weights[covered].sum())
    coverage = 100.0 * covered_weight / total_weight if total_weight else 0.0

    # Penalize extra coverage only in ordinary walkable cells.
    ordinary_mask = grid == 0
    overlap_mask = (coverage_count > 1) & ordinary_mask
    overlap_cells = int(overlap_mask.sum())
    overlap_excess = int(np.maximum(coverage_count[ordinary_mask] - 1, 0).sum())

    uncovered_critical = int((critical_mask & (coverage_count == 0)).sum())
    score = coverage - 3.0 * overlap_excess

    return {
        "coverage": coverage,
        "score": score,
        "coverage_count": coverage_count,
        "overlap_cells": overlap_cells,
        "overlap_excess": overlap_excess,
        "uncovered_critical": uncovered_critical,
    }
