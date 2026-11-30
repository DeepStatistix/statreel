import unittest

import numpy as np

from statreel.clt import SAMPLE_SIZES, simulate_clt


class SimulateCLTTests(unittest.TestCase):
    def test_seed_reproduces_histograms(self):
        first = simulate_clt(seed=7, repeats=2_000)
        second = simulate_clt(seed=7, repeats=2_000)

        for sample_size in SAMPLE_SIZES:
            np.testing.assert_array_equal(
                first.densities[sample_size],
                second.densities[sample_size],
            )

    def test_density_is_finite_and_accounts_for_truncated_tail(self):
        data = simulate_clt(seed=3, repeats=5_000)
        bin_width = data.edges[1] - data.edges[0]

        for density in data.densities.values():
            self.assertTrue(np.all(np.isfinite(density)))
            self.assertGreater(float(density.sum() * bin_width), 0.85)
            self.assertLessEqual(float(density.sum() * bin_width), 1.0)

    def test_rejects_nonpositive_sample_count(self):
        with self.assertRaisesRegex(ValueError, "repeats must be a positive integer"):
            simulate_clt(repeats=0)

    def test_records_the_simulation_count_for_accurate_video_labels(self):
        data = simulate_clt(seed=3, repeats=1_234)

        self.assertEqual(data.repeats, 1_234)


if __name__ == "__main__":
    unittest.main()
