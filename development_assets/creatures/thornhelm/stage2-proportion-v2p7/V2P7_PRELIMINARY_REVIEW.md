# Thornhelm V2.7 — Preliminary Proportion Review

**Review date:** 2026-12-09  
**Candidate:** `THORNHELM_STAGE2_PROPORTION_CALIBRATION_V2P7`  
**Comparison baseline:** V2.6 forequarter anatomy blockout  
**Review state:** Preliminary visual and file-integrity review complete; final Blender reopen/QA gate pending.

## Visual comparison

The V2.7 hero, front, side, rear and textured renders were compared directly with V2.6.

- The body is consistently larger in world scale. The V2.6 scapular/forequarter refinement is retained.
- The front and side silhouettes remain coherent after uniform scaling; no obvious limb inversion or asymmetric shoulder deformation is visible.
- The current source crown is still the original provisional deer antler shape. It is not the finished living-wood crown.
- The textured preview continues to use the source deer coat. Thornhelm's own bark, moss, root-vein, leaf and material identity have not yet been authored.
- The render still reads as a deer at this stage. That is expected for a proportion-only pass and is not character identity approval.

## Measured world proportions

- Uniform scale: 1.50x from the hoof-ground origin.
- Hoof-ground origin: preserved.
- Body length: 2.347319 m (provisional target 2.35 m).
- Withers estimate: 1.537191 m (p95 of the specified anatomical sample; provisional target 1.55 m).
- Current source crown height: 2.550869 m.
- Remaining planned crown extension: 0.499131 m to the provisional 3.05 m tip height.
- Sampled forequarter shoulder mask width: 0.716824 m vs provisional 0.75 m. This mask is not the complete body bounding-box width. The documented early-blockout tolerance is ±0.04 m; the measured value falls within it by 3.2 cm.
- Full-body scale must still be checked against the player and Zephyra before final scale sign-off.

## Independent GLB and render file checks

The downloaded V2.7 candidate package was independently inspected:

- GLB 2.0 container structure: valid.
- Export mesh/node/material: 1 / 1 / 1.
- Embedded PBR images/textures: 3 / 3; the three source image names are present.
- Export geometry: 25,679 vertices, 94,500 indices, 31,500 triangles.
- POSITION, NORMAL and TEXCOORD_0 accessor counts match.
- Hero/front/side/rear/textured PNG files: valid 960 × 960 images.
- The saved Blender project file exists and has a Blender file header. A clean background reopen check still needs the current Actions run to complete.

## Known technical limitation

The source LOD topology is preserved exactly, but it is inherited open topology:
- 246 connected components.
- 19,372 boundary edges.
- 102 wire edges.
- 0 non-manifold edges.

Retopology is required before rigging. No rig or animation is approved or present.

## Gate decision

V2.7 is **not yet accepted as the final proportion baseline**. The render and file inspection support the scale correction, and the GLB/PBR/PNG integrity checks pass. The manifest now records the shoulder-mask tolerance transparently. The final gate remains pending until the current GitHub Actions run completes the updated tolerance check and reopens the saved Blender project.

No head identity, living-wood antler redesign, armor, final PBR materials, retopology, rig, animation or runtime integration is claimed complete.
