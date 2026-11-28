import itertools
import math
import random
import time
import numpy as np

from .visibility import DIRECTIONS, camera_visibility
from .objective import evaluate

def _timed_result(name, placements, scenario, fov, max_range, explored, started, note):
    metrics = evaluate(placements, scenario, fov=fov, max_range=max_range)
    return {
        "algorithm": name,
        "placements": list(placements),
        "coverage": metrics["coverage"],
        "score": metrics["score"],
        "coverage_count": metrics["coverage_count"],
        "overlap_cells": metrics["overlap_cells"],
        "overlap_excess": metrics["overlap_excess"],
        "uncovered_critical": metrics["uncovered_critical"],
        "explored": int(explored),
        "time_ms": (time.perf_counter() - started) * 1000.0,
        "note": note,
    }

def _prepare_options(scenario, fov, max_range):
    grid = scenario["grid"]
    options = []
    for position in scenario["candidates"]:
        for direction in DIRECTIONS:
            mask = camera_visibility(
                grid, position, direction, fov=fov, max_range=max_range
            )
            options.append((position[0], position[1], direction, mask))
    return options

def backtracking(scenario, camera_count, fov=90, max_range=7):
    """
    Exact combination search over the candidate mounting points and 8 directions.
    Each mounting point may be selected at most once.
    """
    started = time.perf_counter()
    options_by_position = []
    for position in scenario["candidates"]:
        choices = []
        for direction in DIRECTIONS:
            mask = camera_visibility(
                scenario["grid"], position, direction,
                fov=fov, max_range=max_range
            )
            choices.append((position[0], position[1], direction, mask))
        options_by_position.append(choices)

    best_score = -float("inf")
    best_placements = []
    explored = 0
    completed_configurations = 0
    search_limit = 400000
    limit_reached = False
    n = len(options_by_position)

    def search(start_index, chosen, combined_count):
        nonlocal best_score, best_placements, explored, completed_configurations, limit_reached
        if limit_reached:
            return
        if len(chosen) == camera_count:
            explored += 1
            completed_configurations += 1
            # Visibility masks were precomputed once per candidate/direction.
            # Score the selected masks directly instead of recalculating geometry
            # for every complete configuration.
            counts = np.sum(np.stack([p[3] for p in chosen], axis=0), axis=0)
            grid = scenario["grid"]
            valid = (grid == 0) | (grid == 2)
            critical = grid == 2
            weights = np.where(critical, 5.0, 1.0)
            total_weight = float(weights[valid].sum())
            covered = (counts > 0) & valid
            coverage = 100.0 * float(weights[covered].sum()) / total_weight
            ordinary = grid == 0
            overlap_excess = int(np.maximum(counts[ordinary] - 1, 0).sum())
            score = coverage - 3.0 * overlap_excess
            if score > best_score:
                best_score = score
                best_placements = [(p[0], p[1], p[2]) for p in chosen]
            if completed_configurations >= search_limit:
                limit_reached = True
            return
        remaining_needed = camera_count - len(chosen)
        if n - start_index < remaining_needed:
            return

        for idx in range(start_index, n - remaining_needed + 1):
            if limit_reached:
                break
            for option in options_by_position[idx]:
                explored += 1
                chosen.append(option)
                search(idx + 1, chosen, combined_count)
                chosen.pop()
                if limit_reached:
                    break

    search(0, [], None)
    note = (
        "Search safety limit reached after 400,000 complete configurations. This is the best solution found within the limit, not a guaranteed global optimum. Reduce the camera count or candidate points for an exhaustive result."
        if limit_reached else
        "Exhaustively evaluates all combinations of the selected number of distinct candidate positions and their eight directions. Exact within this discretized search space."
    )
    return _timed_result(
        "Backtracking", best_placements, scenario, fov, max_range,
        explored, started, note
    )

def _random_state(candidates, camera_count, rng):
    chosen = rng.sample(list(candidates), camera_count)
    return [(r, c, rng.choice(DIRECTIONS)) for r, c in chosen]

def _neighbor(state, candidates, rng):
    new_state = list(state)
    i = rng.randrange(len(new_state))
    occupied = {(p[0], p[1]) for j, p in enumerate(new_state) if j != i}
    available = [p for p in candidates if p not in occupied]
    if not available:
        return new_state
    if rng.random() < 0.5:
        r, c = rng.choice(available)
        direction = new_state[i][2]
        new_state[i] = (r, c, direction)
    else:
        r, c, _ = new_state[i]
        direction = rng.choice(DIRECTIONS)
        new_state[i] = (r, c, direction)
    return new_state

def hill_climbing(scenario, camera_count, fov=90, max_range=7, seed=42):
    started = time.perf_counter()
    rng = random.Random(seed)
    candidates = list(scenario["candidates"])
    best_state = None
    best_score = -float("inf")
    explored = 0

    # A few deterministic random restarts improve robustness while remaining Hill Climbing.
    for restart in range(6):
        current = _random_state(candidates, camera_count, rng)
        current_score = evaluate(current, scenario, fov, max_range)["score"]
        explored += 1
        for _ in range(180):
            candidate = _neighbor(current, candidates, rng)
            score = evaluate(candidate, scenario, fov, max_range)["score"]
            explored += 1
            if score > current_score:
                current, current_score = candidate, score
            else:
                # Count and stop a restart after a stretch without improvement.
                pass
        if current_score > best_score:
            best_state, best_score = current, current_score

    return _timed_result(
        "Hill Climbing", best_state, scenario, fov, max_range,
        explored, started,
        "Uses six random restarts and accepts only strictly improving neighboring configurations. It may converge to a local optimum."
    )

def simulated_annealing(scenario, camera_count, fov=90, max_range=7, seed=42):
    started = time.perf_counter()
    rng = random.Random(seed)
    candidates = list(scenario["candidates"])
    current = _random_state(candidates, camera_count, rng)
    current_score = evaluate(current, scenario, fov, max_range)["score"]
    best_state = list(current)
    best_score = current_score
    explored = 1

    temperature = 12.0
    cooling = 0.985
    steps = 900

    for _ in range(steps):
        candidate = _neighbor(current, candidates, rng)
        candidate_score = evaluate(candidate, scenario, fov, max_range)["score"]
        explored += 1
        change = candidate_score - current_score

        if change >= 0 or rng.random() < math.exp(change / max(temperature, 1e-9)):
            current, current_score = candidate, candidate_score

        if current_score > best_score:
            best_state, best_score = list(current), current_score

        temperature *= cooling

    return _timed_result(
        "Simulated Annealing", best_state, scenario, fov, max_range,
        explored, started,
        "Uses a cooling schedule and probabilistically accepts some worse moves early in the search to help escape local optima."
    )
