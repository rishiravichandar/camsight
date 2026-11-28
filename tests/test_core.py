import unittest
import numpy as np

from safesight.scenarios import load_scenario
from safesight.visibility import camera_visibility
from safesight.objective import evaluate
from safesight.engine import run_algorithm

class CamSightTests(unittest.TestCase):
    def test_scenarios_have_candidates(self):
        for name in ["Small Office", "Large Building"]:
            scenario = load_scenario(name)
            self.assertGreater(len(scenario["candidates"]), 0)
            self.assertEqual(scenario["grid"].ndim, 2)

    def test_restricted_area_not_visible(self):
        scenario = load_scenario("Small Office")
        mask = camera_visibility(scenario["grid"], scenario["candidates"][0], 0, 90, 10)
        self.assertFalse(mask[scenario["grid"] == 3].any())

    def test_algorithms_return_valid_number_of_cameras(self):
        scenario = load_scenario("Small Office")
        for name in ["Backtracking", "Hill Climbing", "Simulated Annealing"]:
            result = run_algorithm(name, scenario, 2, 90, 6, seed=7)
            self.assertEqual(len(result["placements"]), 2)
            self.assertGreaterEqual(result["coverage"], 0)
            self.assertLessEqual(result["coverage"], 100)

if __name__ == "__main__":
    unittest.main()
