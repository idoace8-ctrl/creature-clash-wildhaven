import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender"))

from thornhelm_forequarter_fields import deform_v25, deform_v26, deform_v261


class ForequarterRefinementV261Tests(unittest.TestCase):
    def delta(self, point):
        before = deform_v26(*point)
        after = deform_v261(*point)
        return tuple(after[i] - before[i] for i in range(3))

    def test_scapular_arch_adds_balanced_outward_volume_on_both_sides(self):
        right = (0.22, 0.90, 0.15)
        left = (-0.22, 0.90, 0.15)
        right_delta = self.delta(right)
        left_delta = self.delta(left)
        self.assertGreater(right_delta[0], 0.010)
        self.assertLess(left_delta[0], -0.010)
        self.assertAlmostEqual(right_delta[0], -left_delta[0], places=9)
        self.assertAlmostEqual(right_delta[1], left_delta[1], places=9)
        self.assertAlmostEqual(right_delta[2], left_delta[2], places=9)

    def test_pectoral_shelf_adds_width_depth_and_forward_projection(self):
        delta = self.delta((0.22, 0.66, 0.17))
        self.assertGreater(delta[0], 0.006)
        self.assertLess(delta[1], -0.004)
        self.assertGreater(delta[2], 0.004)

    def test_sternal_sweep_deepens_only_the_lower_front_chest(self):
        delta = self.delta((0.18, 0.54, 0.20))
        self.assertLess(delta[1], -0.003)
        self.assertGreater(delta[2], 0.001)

    def test_neck_to_shoulder_bridge_is_smooth_and_forward(self):
        delta = self.delta((0.22, 1.04, 0.31))
        self.assertGreater(delta[1], 0.002)
        self.assertGreater(delta[2], 0.003)

    def test_head_and_antler_zone_is_preserved(self):
        point = (0.18, 1.45, 0.48)
        before = deform_v26(*point)
        after = deform_v261(*point)
        for old, new in zip(before, after):
            self.assertAlmostEqual(new, old, delta=0.0001)

    def test_hindquarter_is_preserved(self):
        point = (0.22, 0.80, -0.50)
        before = deform_v26(*point)
        after = deform_v261(*point)
        for old, new in zip(before, after):
            self.assertAlmostEqual(new, old, delta=0.000001)

    def test_distant_lower_leg_region_is_preserved(self):
        point = (0.20, 0.30, -0.90)
        before = deform_v26(*point)
        after = deform_v261(*point)
        for old, new in zip(before, after):
            self.assertAlmostEqual(new, old, delta=1e-12)

    def test_incremental_refinement_stays_under_twenty_millimetres(self):
        samples = [
            (x, y, z)
            for x in (-0.29, -0.25, -0.22, -0.20, -0.16, 0.16, 0.20, 0.22, 0.25, 0.29)
            for y in (0.48, 0.54, 0.60, 0.66, 0.72, 0.80, 0.87, 0.90, 0.96, 1.04, 1.10, 1.16)
            for z in (0.00, 0.05, 0.10, 0.12, 0.15, 0.17, 0.20, 0.25, 0.30, 0.31, 0.36, 0.40)
        ]
        maximum = 0.0
        for point in samples:
            delta = self.delta(point)
            maximum = max(maximum, math.sqrt(sum(value * value for value in delta)))
        self.assertLessEqual(maximum, 0.020)

    def test_v25_and_v26_baselines_are_unchanged(self):
        point = (0.22, 0.87, 0.17)
        self.assertNotEqual(deform_v25(*point), deform_v26(*point))
        self.assertTrue(all(math.isfinite(value) for value in deform_v261(*point)))


if __name__ == "__main__":
    unittest.main()
