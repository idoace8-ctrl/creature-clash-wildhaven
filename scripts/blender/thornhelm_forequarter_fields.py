"""Pure-Python Thornhelm anatomy and proportion fields.

Coordinate contract inherited from V18: X=width, Y=height, Z=body length;
all inputs and pre-scale outputs are metres in V18 world space.
"""
from __future__ import annotations

import math

THORNHELM_V27_SCALE = 1.50
THORNHELM_TARGET_WITHERS_HEIGHT_M = 1.55
THORNHELM_TARGET_BODY_LENGTH_M = 2.35
THORNHELM_TARGET_SHOULDER_WIDTH_M = 0.75
THORNHELM_TARGET_SHOULDER_WIDTH_TOLERANCE_M = 0.04
THORNHELM_TARGET_ANTLER_TIP_HEIGHT_M = 3.05
V27_SHOULDER_WIDTH_BOOST = 0.10


def gaussian(value: float, center: float, spread: float) -> float:
    if spread <= 0.0:
        raise ValueError("Gaussian spread must be positive")
    return math.exp(-0.5 * ((value - center) / spread) ** 2)


def _weights(x: float, y: float, z: float) -> dict[str, float]:
    lateral = min(1.0, abs(x) / 0.20) ** 1.5
    return {
        "shoulder_mass": gaussian(z, 0.12, 0.16) * gaussian(y, 0.84, 0.17),
        "chest_under": gaussian(z, 0.10, 0.16) * gaussian(y, 0.58, 0.16),
        "hindquarter_mass": gaussian(z, -0.52, 0.19) * gaussian(y, 0.78, 0.22),
        "neck_blend": gaussian(z, 0.34, 0.14) * gaussian(y, 1.10, 0.18),
        "thoracic_barrel": gaussian(z, 0.02, 0.22) * gaussian(y, 0.70, 0.18),
        "brisket_projection": gaussian(z, 0.10, 0.15) * gaussian(y, 0.52, 0.13),
        "scapular_dome": gaussian(z, 0.17, 0.10) * gaussian(y, 0.87, 0.12) * lateral,
        "scapular_crest": gaussian(z, 0.15, 0.09) * gaussian(y, 0.99, 0.07) * lateral,
        "foreleg_transition": gaussian(z, -0.005, 0.075) * gaussian(y, 0.68, 0.085) * lateral,
        "proportion_shoulder": gaussian(z, 0.12, 0.19) * gaussian(y, 0.84, 0.18) * lateral,
    }


def deformation_weights(x: float, y: float, z: float) -> dict[str, float]:
    """Expose named, dimensionless fields for diagnostics and QA metrics."""
    return _weights(x, y, z)


def deform_v25(x: float, y: float, z: float) -> tuple[float, float, float]:
    """Reproduce the V2.5 deformation exactly for a given V18 world point."""
    weights = _weights(x, y, z)
    shoulder = weights["shoulder_mass"]
    chest_under = weights["chest_under"]
    hindquarter = weights["hindquarter_mass"]
    neck = weights["neck_blend"]
    barrel = weights["thoracic_barrel"]
    brisket = weights["brisket_projection"]

    new_x = x * (1.0 + 0.100 * shoulder + 0.048 * hindquarter + 0.025 * neck + 0.030 * barrel)
    new_y = y - 0.027 * chest_under - 0.012 * brisket
    new_z = z + 0.004 * shoulder + 0.015 * brisket
    return new_x, new_y, new_z


def deform_v26(x: float, y: float, z: float) -> tuple[float, float, float]:
    """Apply the measured V2.6 scapular and foreleg-root refinement on V2.5."""
    v25_x, v25_y, v25_z = deform_v25(x, y, z)
    weights = _weights(x, y, z)
    side = 1.0 if x >= 0.0 else -1.0
    scapular_dome = weights["scapular_dome"]
    scapular_crest = weights["scapular_crest"]
    foreleg_transition = weights["foreleg_transition"]

    new_x = v25_x + side * (0.006 * scapular_dome - 0.006 * foreleg_transition)
    new_y = v25_y + 0.004 * scapular_crest
    new_z = v25_z - 0.003 * foreleg_transition
    return new_x, new_y, new_z


def deform_v27_shape(x: float, y: float, z: float) -> tuple[float, float, float]:
    """Carry V2.6 forward and add a smooth 10% upper-shoulder width correction."""
    v26_x, v26_y, v26_z = deform_v26(x, y, z)
    shoulder_weight = _weights(x, y, z)["proportion_shoulder"]
    return (
        v26_x * (1.0 + V27_SHOULDER_WIDTH_BOOST * shoulder_weight),
        v26_y,
        v26_z,
    )


def scale_to_v27(
    x: float, y: float, z: float, scale: float = THORNHELM_V27_SCALE
) -> tuple[float, float, float]:
    """Scale uniformly around the hoof-ground/root origin (0, 0, 0)."""
    if scale <= 0.0:
        raise ValueError("Proportion scale must be positive")
    return x * scale, y * scale, z * scale


def deform_v27(x: float, y: float, z: float) -> tuple[float, float, float]:
    """Return the proportion-calibrated V2.7 point in final metre coordinates."""
    return scale_to_v27(*deform_v27_shape(x, y, z))
