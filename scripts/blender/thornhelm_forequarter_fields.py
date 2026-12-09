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
        "shoulder_arch": gaussian(z, 0.15, 0.15) * gaussian(y, 0.90, 0.16) * lateral,
        "pectoral_shelf": gaussian(z, 0.17, 0.13) * gaussian(y, 0.66, 0.13) * lateral,
        "sternal_sweep": gaussian(z, 0.20, 0.14) * gaussian(y, 0.54, 0.12),
        "neck_shoulder_blend": gaussian(z, 0.31, 0.14) * gaussian(y, 1.04, 0.15) * lateral,
        "thoracic_shield": gaussian(z, 0.16, 0.17) * gaussian(y, 0.89, 0.17) * lateral,
        "pectoral_keel": gaussian(z, 0.17, 0.16) * gaussian(y, 0.64, 0.15) * lateral,
        "sternal_plate": gaussian(z, 0.20, 0.18) * gaussian(y, 0.52, 0.14),
        "neck_saddle": gaussian(z, 0.31, 0.16) * gaussian(y, 1.06, 0.17) * lateral,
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
    """Reproduce the measured V2.6 forequarter baseline exactly."""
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


def deform_v261(x: float, y: float, z: float) -> tuple[float, float, float]:
    """Add a fuller but smoothly blended shoulder/chest junction to V2.6.

    The new fields create a rounded scapular arch, a forward pectoral shelf,
    a shallow sternal sweep and a soft neck-to-shoulder bridge. They are
    symmetric, localized, and fade continuously into the V2.6 silhouette.
    """
    v26_x, v26_y, v26_z = deform_v26(x, y, z)
    weights = _weights(x, y, z)
    side = 1.0 if x >= 0.0 else -1.0

    shoulder_arch = weights["shoulder_arch"]
    pectoral_shelf = weights["pectoral_shelf"]
    sternal_sweep = weights["sternal_sweep"]
    neck_shoulder_blend = weights["neck_shoulder_blend"]

    # Anatomical envelope: up to 12 mm of scapular width, 8 mm of pectoral
    # width, and smaller vertical/forward shifts to avoid a balloon-like chest.
    new_x = v26_x + side * (0.012 * shoulder_arch + 0.008 * pectoral_shelf)
    new_y = (
        v26_y
        + 0.003 * neck_shoulder_blend
        - 0.006 * pectoral_shelf
        - 0.004 * sternal_sweep
    )
    new_z = (
        v26_z
        + 0.006 * pectoral_shelf
        + 0.004 * neck_shoulder_blend
        + 0.002 * sternal_sweep
    )
    return new_x, new_y, new_z



def deform_v262(x: float, y: float, z: float) -> tuple[float, float, float]:
    """Strengthen the Thornhelm forequarter into a readable natural shield form."""
    v261_x, v261_y, v261_z = deform_v261(x, y, z)
    weights = _weights(x, y, z)
    side = 1.0 if x >= 0.0 else -1.0

    # Smoothly fade the new forequarter fields before the head/skull region.
    # This leaves the face, ears, antler pedicles and antlers untouched.
    head_t = max(0.0, min(1.0, (1.42 - y) / 0.14))
    head_gate = head_t * head_t * (3.0 - 2.0 * head_t)

    shield = weights["thoracic_shield"] * head_gate
    keel = weights["pectoral_keel"] * head_gate
    sternum = weights["sternal_plate"] * head_gate
    neck_saddle = weights["neck_saddle"] * head_gate

    # Controlled 65% sculpt envelope; combined mesh displacement is QA-gated.
    new_x = v261_x + side * (
        0.0182 * shield
        + 0.0117 * keel
        + 0.0052 * neck_saddle
    )
    new_y = (
        v261_y
        + 0.0052 * shield
        - 0.0117 * keel
        - 0.0078 * sternum
        + 0.0026 * neck_saddle
    )
    new_z = (
        v261_z
        + 0.0065 * shield
        + 0.0143 * keel
        + 0.0130 * sternum
        + 0.0091 * neck_saddle
    )
    return new_x, new_y, new_z
