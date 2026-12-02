from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
import zipfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cloud_asset_sources import discover_creature_assets, extract_archive_safely


class CloudAssetSourceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def _create_foundation_archive(self, name: str = "CREATURE_CLASH_WILDHAVEN_Foundation_0.4.zip") -> Path:
        archive_path = self.root / name
        canonical = b"same-glb-binary"
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(
                "CREATURE_CLASH_WILDHAVEN_Foundation_0.4/assets/creatures/zephyra/zephyra.glb",
                canonical,
            )
            archive.writestr(
                "CREATURE_CLASH_WILDHAVEN_Foundation_0.4/public/assets/creatures/zephyra/zephyra.glb",
                canonical,
            )
            archive.writestr(
                "CREATURE_CLASH_WILDHAVEN_Foundation_0.4/docs/readme.txt", "not an asset"
            )
        return archive_path

    def test_discovers_foundation_zip_and_deduplicates_public_copy(self) -> None:
        archive_path = self._create_foundation_archive()
        with discover_creature_assets(self.root) as result:
            self.assertEqual(len(result.archives), 1)
            self.assertEqual(result.archives[0].file, archive_path.name)
            self.assertEqual(result.candidate_count, 2)
            self.assertEqual(result.duplicate_count, 1)
            self.assertEqual(len(result.assets), 1)
            self.assertEqual(result.assets[0].source, "foundation_archive")
            self.assertTrue(result.assets[0].path.is_file())
            self.assertEqual(result.assets[0].path.read_bytes(), b"same-glb-binary")
            self.assertIn("assets/creatures/zephyra/zephyra.glb", result.assets[0].relative_path)

    def test_direct_repository_asset_takes_precedence_over_zip_copy(self) -> None:
        self._create_foundation_archive()
        direct = self.root / "assets/creatures/zephyra/zephyra.glb"
        direct.parent.mkdir(parents=True)
        direct.write_bytes(b"same-glb-binary")

        with discover_creature_assets(self.root) as result:
            self.assertEqual(len(result.assets), 1)
            self.assertEqual(result.assets[0].source, "repository")
            self.assertEqual(result.assets[0].path, direct)
            self.assertEqual(result.duplicate_count, 2)

    def test_finds_direct_gltf_folder_without_a_project_archive(self) -> None:
        model = self.root / "models/creatures/aquoris/aquoris.gltf"
        model.parent.mkdir(parents=True)
        model.write_text('{"asset":{"version":"2.0"}}', encoding="utf-8")

        with discover_creature_assets(self.root) as result:
            self.assertEqual(len(result.assets), 1)
            self.assertEqual(result.assets[0].relative_path, "models/creatures/aquoris/aquoris.gltf")
            self.assertEqual(len(result.archives), 0)

    def test_rejects_path_traversal_in_archives(self) -> None:
        archive_path = self.root / "unsafe.zip"
        with zipfile.ZipFile(archive_path, "w") as archive:
            archive.writestr("../escape.glb", b"not allowed")

        with self.assertRaisesRegex(ValueError, "Unsafe path"):
            extract_archive_safely(archive_path, self.root / "unpacked")
        self.assertFalse((self.root / "escape.glb").exists())

    def test_enforces_unpacked_limit_on_actual_streamed_bytes(self) -> None:
        import cloud_asset_sources

        archive_path = self.root / "oversized.zip"
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("assets/creatures/oversized.glb", b"x" * 4096)

        old_limit = cloud_asset_sources.MAX_ARCHIVE_UNPACKED_BYTES
        cloud_asset_sources.MAX_ARCHIVE_UNPACKED_BYTES = 1024
        try:
            with self.assertRaisesRegex(ValueError, "512 MiB safety limit"):
                extract_archive_safely(archive_path, self.root / "oversized")
        finally:
            cloud_asset_sources.MAX_ARCHIVE_UNPACKED_BYTES = old_limit

    def test_does_not_discover_partial_files_from_an_invalid_archive(self) -> None:
        archive_path = self._create_foundation_archive()
        # Append an unsafe entry after valid model files. The whole archive
        # must be rejected, not partially scanned.
        with zipfile.ZipFile(archive_path, "a") as archive:
            archive.writestr("../outside.glb", b"unsafe")

        with discover_creature_assets(self.root) as result:
            self.assertEqual(len(result.assets), 0)
            self.assertEqual(len(result.archive_errors), 1)
            self.assertEqual(result.archives, ())

    def test_reports_corrupt_foundation_archive_without_crashing_discovery(self) -> None:
        (self.root / "CREATURE_CLASH_WILDHAVEN_Foundation_broken.zip").write_bytes(b"not a zip")
        with discover_creature_assets(self.root) as result:
            self.assertEqual(len(result.assets), 0)
            self.assertEqual(len(result.archive_errors), 1)
            self.assertIn("not a zip file", result.archive_errors[0]["error"])


if __name__ == "__main__":
    unittest.main()
