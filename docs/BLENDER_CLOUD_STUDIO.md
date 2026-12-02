# Blender Cloud Studio — Foundation ZIP aware pipeline

## Purpose

The GitHub Actions workflow runs Blender in background mode on a temporary GitHub-hosted runner. It imports existing GLB/GLTF creature assets, saves a .blend studio scene, exports normalized GLB files, and writes build_manifest.json.

This is an import/packaging pipeline. It does not generate finished organic creature models, sculpting, UVs, textures, deformation rigs, or final animation sets from scratch.

## Asset discovery order

The pipeline searches assets/creatures/, models/creatures/, public/assets/creatures/, and public/models/creatures/. It also safely extracts top-level files matching CREATURE_CLASH_WILDHAVEN_Foundation_*.zip into a temporary directory and searches the same folder patterns inside the archive. ZIP paths that attempt directory traversal, symbolic links, or excessive expansion are rejected.

When an identical model appears in both the canonical assets/ directory and Vite's public/assets/ copy, SHA-256 deduplication imports it only once. A canonical repository copy takes precedence over an archived copy.

## Build acceptance rules

The GitHub workflow passes --require-assets. A run must discover at least one asset, import it into Blender, and export it again as GLB. A zero-asset or partial import/export is a failed build, not a successful empty studio.

build_manifest.json records Blender version, source archives and extracted file counts, candidate and duplicate asset counts, imported source files and Blender object counts, exported GLB names, import/export/archive errors, and overall build status.

## Web build compatibility patch

The Foundation 0.4 archive does not currently contain the standard Vite ambient type declaration for CSS imports. The workflow overlays ci/foundation-overlays/vite-env.d.ts into the extracted project's src/ directory before TypeScript validation, then publishes a 14-day wildhaven-foundation-0.4-patched-source artifact. The original ZIP in the repository is not silently overwritten.

## Blender dependencies

The Blender job installs Ubuntu's python3-numpy package in addition to Blender because the packaged glTF importer imports NumPy. The runner exposes Ubuntu's Python package directory through PYTHONPATH.

## Triggering and jobs

The workflow can be started manually from GitHub Actions. It also runs automatically on pushes to main when the Blender workflow, CI overlays, scripts, or Foundation ZIP changes.

The validate-game job extracts the Foundation project, applies the Vite CSS type declaration, installs npm dependencies, runs offline validation, and creates the Vite production build. The package-creatures job runs Python asset-discovery tests, installs Blender plus NumPy, imports creature assets, saves the .blend scene, and exports GLB files.

Web, patched-source, and Blender artifacts are temporary and retained for 14 days. They are not permanent project storage. A successful CI build does not imply that the browser game was tested on a physical Android device.

## Babylon.js loader API correction

The Foundation archive used the legacy SceneLoader.LoadAssetContainerAsync class API. The real Babylon.js 9.38.1 type check rejects its old call signature. The CI source overlay replaces it with the module-level LoadAssetContainerAsync function and updates the offline API stub to match. This follows the current Babylon.js loading documentation and keeps the AssetContainer lifecycle unchanged.

The Foundation project's source-contract test also now asserts the modern module-level loader call, rather than requiring the legacy SceneLoader class API. This keeps the test aligned with the corrected Babylon.js implementation.

## Original Art Pass V1

The Blender job now also runs scripts/blender/generate_wildhaven_art_v1.py. It creates an original first-pass Emerald Meadows environment slice, a new Zephyra model/rig/animation test asset, and a reusable wind/bond VFX mesh kit. Outputs are uploaded as the separate 14-day wildhaven-art-v1 artifact:

- WILDHAVEN_Emerald_Meadows_Zephyra_Art_V1.blend — editable Blender source scene.
- emerald_meadows_environment_v1.glb — first 80 × 80 m environment art slice.
- zephyra_art_v1.glb — new Zephyra mesh with rig/animation contract checks.
- wind_and_bond_vfx_kit_v1.glb — static mesh sources for wind/bond VFX.
- emerald_meadows_overview.png and zephyra_art_v1_preview.png — Blender render previews.
- wildhaven_art_v1_manifest.json — Blender version, output sizes, GLB node/mesh/material/skin/animation counts, and validation warnings.

This is a procedural original art pass and a foundation for iterative sculpting, UV/texture painting, rig polish, LODs and runtime integration. It is not labelled final art. The game runtime and physical Android device still require separate validation.
