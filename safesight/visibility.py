import math
import numpy as np

DIRECTIONS = [0, 45, 90, 135, 180, 225, 270, 315]

def _line_cells(r0, c0, r1, c1):
    """Integer Bresenham line from camera cell to target cell."""
    cells = []
    dr = abs(r1 - r0)
    dc = abs(c1 - c0)
    sr = 1 if r0 < r1 else -1
    sc = 1 if c0 < c1 else -1
    err = dc - dr
    r, c = r0, c0
    while True:
        cells.append((r, c))
        if r == r1 and c == c1:
            break
        e2 = 2 * err
        if e2 > -dr:
            err -= dr
            c += sc
        if e2 < dc:
            err += dc
            r += sr
    return cells

def camera_visibility(grid, position, direction, fov=90, max_range=7):
    """
    Return boolean mask of visible walkable/critical cells.
    Grid codes: 0 walkable, 1 wall, 2 critical, 3 restricted.
    Direction convention: 0=east, 90=north, 180=west, 270=south.
    """
    rows, cols = grid.shape
    cr, cc = position
    visible = np.zeros_like(grid, dtype=bool)
    visible[cr, cc] = True
    half = fov / 2.0

    for r in range(rows):
        for c in range(cols):
            if grid[r, c] in (1, 3):
                continue
            dr = r - cr
            dc = c - cc
            distance = math.hypot(dr, dc)
            if distance == 0 or distance > max_range:
                continue

            # Convert row/column displacement to standard x/y angle.
            angle = math.degrees(math.atan2(-dr, dc)) % 360
            difference = abs((angle - direction + 180) % 360 - 180)
            if difference > half:
                continue

            line = _line_cells(cr, cc, r, c)
            blocked = False
            for lr, lc in line[1:-1]:
                if grid[lr, lc] == 1:
                    blocked = True
                    break
            if not blocked:
                visible[r, c] = True

    # Never count restricted areas as visible.
    visible[grid == 3] = False
    return visible
