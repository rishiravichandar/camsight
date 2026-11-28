from .algorithms import backtracking, hill_climbing, simulated_annealing

def run_algorithm(name, scenario, camera_count, fov=90, max_range=7, seed=42):
    if camera_count > len(scenario["candidates"]):
        raise ValueError("Camera count cannot exceed the number of candidate mounting points.")
    if name == "Backtracking":
        return backtracking(scenario, camera_count, fov, max_range)
    if name == "Hill Climbing":
        return hill_climbing(scenario, camera_count, fov, max_range, seed)
    if name == "Simulated Annealing":
        return simulated_annealing(scenario, camera_count, fov, max_range, seed)
    raise ValueError(f"Unknown algorithm: {name}")

def compare_algorithms(scenario, camera_count, fov=90, max_range=7, seed=42):
    names = ["Backtracking", "Hill Climbing", "Simulated Annealing"]
    return [
        run_algorithm(name, scenario, camera_count, fov, max_range, seed)
        for name in names
    ]
