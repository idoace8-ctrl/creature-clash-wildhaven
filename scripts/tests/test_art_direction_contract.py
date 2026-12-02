from __future__ import annotations

import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class WildhavenArtDirectionTests(unittest.TestCase):
    def test_art_direction_covers_all_regions_and_creatures(self) -> None:
        brief = (ROOT / "docs/ART_DIRECTION_V1.md").read_text(encoding="utf-8")
        for name in (
            "Emerald Meadows", "Whispering River", "Forgotten Observatory",
            "ZEPHYRA", "PYROCLAW", "AQUORIS", "MOSSBACK", "LUMIBUN", "UMBRAFANG",
        ):
            self.assertIn(name, brief)
        self.assertIn("Mobil varlık bütçeleri", brief)
        self.assertIn("Blender → GLB → Babylon", brief)

    def test_blender_generator_is_valid_python_and_has_expected_outputs(self) -> None:
        script_path = ROOT / "scripts/blender/generate_wildhaven_art_v1.py"
        source = script_path.read_text(encoding="utf-8")
        ast.parse(source, filename=str(script_path))
        for required in (
            "create_environment", "create_zephyra", "create_vfx",
            "emerald_meadows_environment_v1.glb", "zephyra_art_v1.glb",
            "wind_glide_vfx_v1.glb", "bond_vfx_v1.glb", "wildhaven_art_v1_manifest.json",
        ):
            self.assertIn(required, source)

    def test_generator_does_not_claim_final_art_or_mobile_validation(self) -> None:
        source = (ROOT / "scripts/blender/generate_wildhaven_art_v1.py").read_text(encoding="utf-8")
        self.assertIn("not a claim of final sculpt/hand-painted production art", source)
        self.assertIn("No browser or physical Android runtime test", source)
        self.assertIn("export_yup=False", source)


if __name__ == "__main__":
    unittest.main()
