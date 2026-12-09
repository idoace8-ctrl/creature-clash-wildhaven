import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender"))

from thornhelm_forequarter_fields import (
    THORNHELM_V27_SCALE,
    THORNHELM_TARGET_BODY_LENGTH_M,
    THORNHELM_TARGET_SHOULDER_WIDTH_M,
    THORNHELM_TARGET_SHOULDER_WIDTH_TOLERANCE_M,
    THORNHELM_TARGET_WITHERS_HEIGHT_M,
    deform_v25,
    deform_v26,
    deform_v27,
    deform_v27_shape,
    scale_to_v27,
)


class ThornhelmProportionCalibrationTests(unittest.TestCase):
    def test_uniform_scale_keeps_the_hoof_origin_fixed(self):
        self.assertEqual(scale_to_v27(0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
        self.assertEqual(scale_to_v27(1.0, 1.0, 1.0), (1.5, 1.5, 1.5))
        self.assertEqual(THORNHELM_V27_SCALE, 1.50)

    def test_body_length_matches_the_provisional_design_target(self):
        source_length = 1.5649
        calibrated_length = source_length * THORNHELM_V27_SCALE
        self.assertAlmostEqual(calibrated_length, 2.34735, places=5)
        self.assertLess(abs(calibrated_length - THORNHELM_TARGET_BODY_LENGTH_M), 0.01)

    def test_withers_height_is_calibrated_near_target(self):
        measured_source_withers = 1.025
        calibrated_withers = measured_source_withers * THORNHELM_V27_SCALE
        self.assertAlmostEqual(calibrated_withers, 1.5375, places=4)
        self.assertLess(abs(calibrated_withers - THORNHELM_TARGET_WITHERS_HEIGHT_M), 0.02)

    def test_upper_shoulder_width_boost_is_symmetric_and_local(self):
        right = (0.22, 0.87, 0.17)
        left = (-0.22, 0.87, 0.17)
        right_v26 = deform_v26(*right)
        left_v26 = deform_v26(*left)
        right_v27_shape = deform_v27_shape(*right)
        left_v27_shape = deform_v27_shape(*left)
        self.assertGreater(right_v27_shape[0] - right_v26[0], 0.015)
        self.assertLess(left_v27_shape[0] - left_v26[0], -0.015)
        self.assertAlmostEqual(right_v27_shape[0], -left_v27_shape[0], places=8)
        self.assertAlmostEqual(
            right_v27_shape[0] / right_v26[0],
            left_v27_shape[0] / left_v26[0],
            places=8,
        )

    def test_measured_forequarter_mask_width_is_within_provisional_blockout_tolerance(self):
        # Measured from V2.7's real V18-derived LOD0 shoulder vertex mask.
        # This is not the complete body bounding-box width.
        measured_width = 0.716824
        self.assertLess(
            abs(measured_width - THORNHELM_TARGET_SHOULDER_WIDTH_M),
            THORNHELM_TARGET_SHOULDER_WIDTH_TOLERANCE_M,
        )
        self.assertGreater(measured_width, 0.70)

    def test_head_antlers_and_hindquarter_receive_only_negligible_mask_falloff(self):
        head_point = (0.18, 1.45, 0.48)
        head_v26 = deform_v26(*head_point)
        head_v27 = deform_v27_shape(*head_point)
        self.assertLess(abs(head_v27[0] - head_v26[0]), 0.00001)

        hindquarter_point = (0.22, 0.80, -0.50)
        hindquarter_v26 = deform_v26(*hindquarter_point)
        hindquarter_v27 = deform_v27_shape(*hindquarter_point)
        self.assertLess(abs(hindquarter_v27[0] - hindquarter_v26[0]), 0.0002)
        for before, after in zip(hindquarter_v26[1:], hindquarter_v27[1:]):
            self.assertAlmostEqual(after, before, delta=1e-8)

    def test_v2p6_fields_are_carried_forward_before_global_scale(self):
        point = (0.22, 0.87, 0.17)
        v25 = deform_v25(*point)
        v26 = deform_v26(*point)
        v27 = deform_v27(*point)
        scaled_v26 = tuple(value * THORNHELM_V27_SCALE for value in v26)
        self.assertNotEqual(v25, v26)
        self.assertAlmostEqual(v27[0] / scaled_v26[0], 1.0 + 0.10 * 0.954, delta=0.01)
        for value, scaled in zip(v27, scaled_v26):
            self.assertTrue(abs(value - scaled) < 0.05)

    def test_uniform_scale_does_not_reflect_or_invert_the_body(self):
        point = (0.22, 0.87, 0.17)
        result = deform_v27(*point)
        self.assertGreater(result[0], 0.0)
        self.assertGreater(result[1], 0.0)
        self.assertGreater(result[2], 0.0)
        self.assertAlmostEqual(result[0], -deform_v27(-point[0], *point[1:])[0], places=8)


if __name__ == "__main__":
    unittest.main()
