"""Pure-Python Thornhelm forequarter deformation fields.

Coordinate contract inherited from V18: X=width, Y=height, Z=body length;
all values are metres in V18 world space.
"""
from __future__ import annotations

import math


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
    """Apply a restrained V2.6 scapular and foreleg-root refinement on V2.5."""
    v25_x, v25_y, v25_z = deform_v25(x, y, z)
    weights = _weights(x, y, z)
    side = 1.0 if x >= 0.0 else -1.0
    scapular_dome = weights["scapular_dome"]
    scapular_crest = weights["scapular_crest"]
    foreleg_transition = weights["foreleg_transition"]

    # A 6 mm localized shoulder-cap lift, a 4 mm upper crest, and a 4 mm
    # lateral taper at the foreleg root. All three fade smoothly into V2.5.
    new_x = v25_x + side * (0.006 * scapular_dome - 0.004 * foreleg_transition)
    new_y = v25_y + 0.004 * scapular_crest
    new_z = v25_z - 0.003 * foreleg_transition
    return new_x, new_y, new_z
