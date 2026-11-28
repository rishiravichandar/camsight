import numpy as np

def _make_small_office():
    # 0 = walkable, 1 = wall, 2 = critical, 3 = restricted
    g = np.zeros((14, 18), dtype=int)
    g[0, :] = g[-1, :] = 1
    g[:, 0] = g[:, -1] = 1

    # Internal partitions with door openings
    g[4, 2:8] = 1
    g[4, 10:16] = 1
    g[8, 2:6] = 1
    g[8, 8:16] = 1
    g[2:5, 8] = 1
    g[9:12, 6] = 1

    # Critical entrance/reception and corridor segments
    g[1:3, 8:11] = 2
    g[6:8, 7:11] = 2
    g[11:13, 13:16] = 2

    # Private office area
    g[1:3, 13:16] = 3

    candidates = [
        (1, 2), (1, 6), (1, 11), (1, 16),
        (6, 2), (6, 15), (12, 2), (12, 8),
        (12, 16), (6, 11)
    ]
    return {
        "name": "Small Office",
        "description": "A compact office with reception, corridors, meeting space and a private office zone.",
        "grid": g,
        "candidates": candidates,
    }

def _make_large_building():
    g = np.zeros((20, 26), dtype=int)
    g[0, :] = g[-1, :] = 1
    g[:, 0] = g[:, -1] = 1

    # Horizontal partitions, with gaps for doorways
    for r in [5, 10, 15]:
        g[r, 1:11] = 1
        g[r, 13:25] = 1
    # Vertical partitions
    g[1:5, 8] = 1
    g[6:10, 17] = 1
    g[11:15, 7] = 1
    g[16:19, 13] = 1
    # Additional obstacle blocks / walls
    g[7:9, 3:6] = 1
    g[12:14, 19:22] = 1
    g[3:5, 20:23] = 1

    # Critical entrance, main corridors and emergency exit zones
    g[1:3, 11:15] = 2
    g[8:10, 10:17] = 2
    g[17:19, 21:25] = 2
    g[11:13, 2:5] = 2

    # Restricted/private areas
    g[1:4, 2:5] = 3
    g[16:19, 3:7] = 3

    candidates = [
        (1, 6), (1, 16), (1, 24), (4, 11),
        (6, 2), (6, 12), (6, 23), (9, 5),
        (9, 20), (11, 11), (14, 3), (14, 15),
        (14, 24), (18, 10), (18, 18), (3, 18)
    ]
    return {
        "name": "Large Building",
        "description": "A larger multi-zone building with long corridors, partition walls, priority zones and private rooms.",
        "grid": g,
        "candidates": candidates,
    }

def get_scenario_names():
    return ["Small Office", "Large Building"]

def load_scenario(name):
    if name == "Small Office":
        return _make_small_office()
    if name == "Large Building":
        return _make_large_building()
    raise ValueError(f"Unknown scenario: {name}")
