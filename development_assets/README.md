# Development Assets — NOT PART OF THE PLAYABLE GAME

This folder is a protected work-in-progress archive for creature development.

## Important separation rule

- These files are **not runtime assets** and must never be loaded by the game.
- They must not be copied into the Foundation 0.8 release ZIP or the Pages publish source.
- They must not be included in the game's asset manifest, loader, build inputs, or runtime scene.
- The live playable build is still produced from the tagged Foundation release and the accepted character integration adapter. The development branch is not deployed to Pages.
- A creature is moved from this archive into the playable game only after explicit visual approval, topology/LOD checks, rig/animation validation, attribution/licence review, and a separate integration step.

Each version folder contains a full backup ZIP, a review manifest and notes. Keep previous versions; do not overwrite the last recoverable Blender source until a newer backup has passed validation.

Current project: [Thornhelm](creatures/thornhelm/README.md).
