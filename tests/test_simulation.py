import unittest
import numpy as np
from src.main import AMBIENT, initial_grid, heat_step, simulate, validate

class HeatDiffusionTests(unittest.TestCase):
    def test_assignment_initial_state(self):
        grid = initial_grid()
        self.assertEqual(grid.shape, (50, 50))
        self.assertTrue(np.all(grid[23:28, 23:28] == 100.0))
        self.assertEqual(np.count_nonzero(grid == 100.0), 25)

    def test_boundaries_remain_ambient(self):
        final, _ = simulate(initial_grid(), 0.20, 500)
        self.assertTrue(np.all(final[[0, -1], :] == AMBIENT))
        self.assertTrue(np.all(final[:, [0, -1]] == AMBIENT))

    def test_heat_spreads_and_peak_falls(self):
        initial = initial_grid()
        final, _ = simulate(initial, 0.20, 100)
        self.assertLess(final.max(), initial.max())
        self.assertGreater(final[20, 20], AMBIENT)

    def test_stability_validation(self):
        validate(50, 5, 0.20, 500)
        with self.assertRaises(ValueError):
            validate(50, 5, 0.30, 500)

    def test_step_does_not_modify_previous_grid(self):
        grid = initial_grid()
        before = grid.copy()
        heat_step(grid, 0.20)
        np.testing.assert_array_equal(grid, before)

if __name__ == "__main__":
    unittest.main()
