# Thornhelm V2.6 — Forequarter Visual Review

**Review date:** 2026-12-09  
**Candidate:** `THORNHELM_STAGE2_FOREQUARTER_V2P6`  
**Compared against:** V2.5 chest/shoulder baseline  
**Decision:** Accept for the forequarter anatomy blockout gate only. This is not final character approval.

## Views inspected

The V2.6 hero / three-quarter, front, side, rear and textured previews were inspected directly and compared side by side with V2.5.

- **Hero / three-quarter:** The front torso reads slightly fuller and more coherent into the shoulder. The change remains restrained and does not create an inflated or spherical muscle mass.
- **Front:** Shoulder and thoracic width are more substantial. The forelegs remain separately readable and the torso does not become square.
- **Side:** The chest-to-shoulder and shoulder-to-foreleg transitions remain recognisably cervid. The upper scapular contour is clearer but still naturalistic.
- **Rear:** Hindquarter and rear-leg silhouette remain effectively unchanged, as intended for this pass.
- **Textured:** The original V18 coat/PBR appearance remains intact. This texture is still a source deer texture, not Thornhelm's final authored coat material.

## Measured V2.6 result

- LOD0: 31,500 triangles.
- Blender LOD0 vertices: 25,784.
- Exported GLB vertices: 25,679 (105 exporter deduplicated vertices).
- V2.6 maximum incremental forequarter displacement over V2.5: 6.353 mm; below the 10 mm refinement budget.
- Scapular dome mean outward offset: 1.858 mm.
- Scapular crest mean vertical lift: 1.371 mm.
- Foreleg-root mean inward offset: 1.188 mm.
- Original topology preserved exactly.

## Remaining limitations

- The current base still visually reads as a white-tailed deer. That is expected at this anatomy-only checkpoint; the head/face, antler identity and living-wood design have not yet been authored in their dedicated stages.
- The source LOD retains 246 connected components, 19,372 boundary edges and 102 wire edges. Retopology is required before rigging.
- The source 4K PBR maps are preserved, but the final Thornhelm coat, bark, moss, leaf and antler materials are not complete.
- No rig, animation, gameplay integration or main-branch merge is approved.

## Gate decision

**Pass:** V2.6 is accepted as the current forequarter anatomy blockout baseline. The chest / shoulder / scapular / foreleg junction is sufficiently improved to proceed to the next planned identity stage.

**Not approved:** final character art, high-detail sculpt, final topology, rigging, animation, final LODs or runtime integration.

## Next planned stage

Proceed to the head identity stage: refine the cervid skull, muzzle bridge and cheek transition; establish deep-set amber eyes with modeled eyelids and a calm guardian expression; keep the antler crown geometry isolated for its dedicated living-wood crown stage. Preserve V2.6 as the forequarter base and do not alter the approved chest/shoulder silhouette without a documented reason.
