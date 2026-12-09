import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender"))

from thornhelm_forequarter_fields import deform_v25, deform_v26, deform_v261, deform_v262


class ForequarterRefinementV262Tests(unittest.TestCase):
    def delta(self, point):
        before = deform_v261(*point)
        after = deform_v262(*point)
        return tuple(after[i] - before[i] for i in range(3))

    def test_thoracic_shield_adds_symmetric_broad_shoulder_width(self):
        right = (0.22, 0.89, 0.16)
        left = (-0.22, 0.89, 0.16)
        right_delta = self.delta(right)
        left_delta = self.delta(left)
        self.assertGreater(right_delta[0], 0.015)
        self.assertLess(left_delta[0], -0.015)
        self.assertAlmostEqual(right_delta[0], -left_delta[0], places=9)
        self.assertAlmostEqual(right_delta[1], left_delta[1], places=9)
        self.assertAlmostEqual(right_delta[2], left_delta[2], places=9)

    def test_pectoral_keel_adds_visible_width_depth_and_forward_shelf(self):
        delta = self.delta((0.22, 0.64, 0.17))
        self.assertGreater(delta[0], 0.010)
        self.assertLess(delta[1], -0.008)
        self.assertGreater(delta[2], 0.010)

    def test_sternal_plate_deepens_the_lower_front_chest(self):
        delta = self.delta((0.18, 0.52, 0.20))
        self.assertLess(delta[1], -0.006)
        self.assertGreater(delta[2], 0.008)

    def test_neck_saddle_blends_forward_without_changing_the_head(self):
        delta = self.delta((0.22, 1.06, 0.31))
        self.assertGreater(delta[0], 0.003)
        self.assertGreater(delta[2], 0.006)

    def test_head_and_antler_zone_is_preserved(self):
        point = (0.18, 1.45, 0.48)
        before = deform_v261(*point)
        after = deform_v262(*point)
        for old, new in zip(before, after):
            self.assertAlmostEqual(new, old, delta=0.0001)

    def test_hindquarter_is_preserved(self):
        point = (0.22, 0.80, -0.50)
        before = deform_v261(*point)
        after = deform_v262(*point)
        for old, new in zip(before, after):
            self.assertAlmostEqual(new, old, delta=0.0001)

    def test_distant_lower_leg_region_is_preserved(self):
        point = (0.20, 0.30, -0.90)
        before = deform_v261(*point)
        after = deform_v262(*point)
        for old, new in zip(before, after):
            self.assertAlmostEqual(new, old, delta=1e-10)

    def test_incremental_refinement_stays_under_thirty_six_millimetres(self):
        samples = [
            (x, y, z)
            for x in (-0.29, -0.25, -0.22, -0.20, -0.16, 0.16, 0.20, 0.22, 0.25, 0.29)
            for y in (0.48, 0.52, 0.58, 0.64, 0.70, 0.80, 0.87, 0.89, 0.96, 1.04, 1.06, 1.14)
            for z in (0.00, 0.05, 0.10, 0.12, 0.15, 0.16, 0.17, 0.20, 0.25, 0.30, 0.31, 0.36, 0.40)
        ]
        maximum = 0.0
        for point in samples:
            delta = self.delta(point)
            maximum = max(maximum, math.sqrt(sum(value * value for value in delta)))
        self.assertLessEqual(maximum, 0.036)

    def test_previous_v25_v26_v261_baselines_remain_available(self):
        point = (0.22, 0.87, 0.17)
        self.assertNotEqual(deform_v25(*point), deform_v26(*point))
        self.assertTrue(all(math.isfinite(value) for value in deform_v261(*point)))
        self.assertTrue(all(math.isfinite(value) for value in deform_v262(*point)))


if __name__ == "__main__":
    unittest.main()
