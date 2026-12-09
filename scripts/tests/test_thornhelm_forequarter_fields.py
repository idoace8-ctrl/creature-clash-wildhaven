import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender"))

from thornhelm_forequarter_fields import deform_v25, deform_v26


class ForequarterRefinementTests(unittest.TestCase):
    def test_scapular_dome_adds_a_small_outward_volume_on_both_sides(self):
        right = (0.22, 0.87, 0.17)
        left = (-0.22, 0.87, 0.17)
        right_v25 = deform_v25(*right)
        right_v26 = deform_v26(*right)
        left_v25 = deform_v25(*left)
        left_v26 = deform_v26(*left)
        self.assertGreater(right_v26[0] - right_v25[0], 0.005)
        self.assertLess(left_v26[0] - left_v25[0], -0.005)
        self.assertAlmostEqual(right_v26[0], -left_v26[0], places=9)

    def test_upper_scapular_crest_lifts_the_outer_shoulder_surface(self):
        point = (0.22, 0.99, 0.15)
        v25 = deform_v25(*point)
        v26 = deform_v26(*point)
        self.assertGreater(v26[1] - v25[1], 0.003)

    def test_foreleg_root_is_slightly_tapered_not_inflated(self):
        point = (0.22, 0.68, -0.005)
        v25 = deform_v25(*point)
        v26 = deform_v26(*point)
        self.assertLess(v26[0] - v25[0], -0.005)
        self.assertLess(v26[2], v25[2])

    def test_head_and_antler_zone_is_preserved(self):
        point = (0.18, 1.45, 0.48)
        v25 = deform_v25(*point)
        v26 = deform_v26(*point)
        for before, after in zip(v25, v26):
            self.assertAlmostEqual(after, before, delta=1e-6)

    def test_hindquarter_is_preserved(self):
        point = (0.22, 0.80, -0.50)
        v25 = deform_v25(*point)
        v26 = deform_v26(*point)
        for before, after in zip(v25, v26):
            self.assertAlmostEqual(after, before, delta=1e-6)

    def test_refinement_does_not_change_distant_regions(self):
        point = (0.20, 0.30, -0.90)
        self.assertEqual(deform_v26(*point), deform_v25(*point))

    def test_incremental_refinement_stays_under_ten_millimetres(self):
        samples = [
            (x, y, z)
            for x in (-0.24, -0.20, 0.20, 0.24)
            for y in (0.60, 0.68, 0.80, 0.87, 0.99, 1.04)
            for z in (-0.08, -0.005, 0.08, 0.15, 0.17, 0.25, 0.32)
        ]
        max_delta = 0.0
        for point in samples:
            before = deform_v25(*point)
            after = deform_v26(*point)
            delta = sum((after[i] - before[i]) ** 2 for i in range(3)) ** 0.5
            max_delta = max(max_delta, delta)
        self.assertLessEqual(max_delta, 0.010)


if __name__ == "__main__":
    unittest.main()
