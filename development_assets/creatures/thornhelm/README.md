# Thornhelm — Development Archive

Thornhelm is an in-progress creature asset. Nothing in this archive is part of the live game.

## Workflow

1. Keep the editable Blender source, imported base source, textures, review renders, manifests and licences in versioned backups.
2. Review the rendered silhouette and surface quality before accepting a version.
3. After visual approval, prepare proper quadruped rigging, weight painting, animation clips and platform LODs.
4. Integrate into the game only through a separate, explicitly approved runtime-integration change.

## Current base

The anatomical base is the Grab3D White-Tailed Deer source. Its source package is CC0-1.0 and discloses AI-assisted generation (Meshy base mesh/textures followed by Blender clean-up). The full source mesh and packed source images are retained in the editable Blender file. Each versioned backup includes the vendor licence and source metadata.

V17: high-detail source adaptation. Archived and preserved at [v17](v17/README.md).
V18: dorsal leaf mantle and antler-root integration, awaiting Blender render validation. [V18 notes](v18/README.md).

All versions are static review candidates unless explicitly stated otherwise. None is currently rigged or playable.
