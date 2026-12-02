# Blender Cloud Studio — Foundation ZIP aware pipeline

## Purpose

The GitHub Actions workflow runs Blender in background mode on a temporary GitHub-hosted runner. It imports existing GLB/GLTF creature assets, saves a `.blend` studio scene, exports normalized GLB files, and writes `build_manifest.json`.

This is an import/packaging pipeline. It does **not** generate finished organic creature models, sculpting, UVs, textures, deformation rigs, or final animation sets from scratch.

## Asset discovery order

The pipeline searches these folders in the repository:

1. `assets/creatures/`
2. `models/creatures/`
3. `public/assets/creatures/`
4. `public/models/creatures/`

It also safely extracts top-level files matching `CREATURE_CLASH_WILDHAVEN_Foundation_*.zip` into a temporary directory and searches the same folder patterns inside the archive. ZIP paths that attempt directory traversal, symbolic links, or excessive expansion are rejected.

When an identical model appears in both the canonical `assets/` directory and Vite's `public/assets/` copy, SHA-256 deduplication imports it only once. A canonical repository copy takes precedence over an archived copy.

## Build acceptance rules

The GitHub workflow passes `--require-assets`. A run must discover at least one asset, import it into Blender, and export it again as GLB. A zero-asset or partial import/export is a failed build, not a successful empty studio.

`build_manifest.json` records:

- Blender version
- Source archives and extracted file counts
- Candidate and duplicate asset counts
- Imported source files and Blender object counts
- Exported GLB names
- Import, export, and archive errors
- Overall build status

## Triggering

The workflow can be started manually from GitHub Actions. It also runs automatically on pushes to `main` when the Blender workflow, scripts, or Foundation ZIP changes.

The workflow has two independent jobs:

- `validate-game` extracts the Foundation project, installs its pinned npm dependencies, runs the JavaScript tests and offline validation, then creates the Vite production build (which includes the official TypeScript check).
- `package-creatures` runs the Python asset-discovery tests, installs Blender, imports the creature assets, saves the `.blend` scene, and exports GLB files.

The `wildhaven-web-build` and Blender artifact are temporary and retained for 14 days. They are not permanent project storage. A successful Blender job does not imply that the browser game was tested on a physical Android device.
