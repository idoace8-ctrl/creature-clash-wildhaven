# PART 2 — THORNHELM ORIGINAL ANATOMY / BLOCKOUT PLAN

**Project:** CREATURE CLASH: WILDHAVEN  
**Status:** Generator and isolated CI workflow authored; first Blender run under validation  
**Branch:** `feature/thornhelm-design-bible-v1`

This stage converts the approved concept direction into a measurable 3D anatomy candidate. It is not the final high-detail production model.

## 1. Modeling rule

Thornhelm is an original cervid build. Do not import, retopologize or reskin Zephyra's Bake3D fox body. Use the existing art direction contract for stylized fantasy, +Y up, +Z forward and 1 Blender unit = 1 metre.

## 2. Anatomy build order

1. **Primary body mass:** unify ribcage, chest, withers, croup, neck, skull and muzzle into a smooth organic base. The voxel union is only a blockout bridge; final sculpting and topology cleanup are later tasks.
2. **Four deer limbs:** construct forelimbs and hindlimbs with visible anatomical transitions and tapered profiles. Keep knee, hock, ankle and hoof alignment clear from front and side.
3. **Cloven hooves:** two separate keratin halves per hoof. Hooves must sit at the ground plane without a floating gap or buried toes.
4. **Head identity:** place orbital surrounds, amber eyes, dark pupils, muzzle, nose and nostrils. Later sculpting must replace any primitive-looking facial transitions.
5. **Antler crown:** two primary beams with tapered branch tines, intentional asymmetry and visible roots at the skull. Preserve the central face opening and a readable external contour.
6. **Living-wood armour:** restrict bark plates to shoulder and upper forelimb areas. Keep the back predominantly fur; no shell or carapace.
7. **Secondary natural detail:** short throat fur, small moss islands, root-vein accents, selected leaf buds and a short deer tail. These are accents, not a substitute for anatomy.

## 3. Proportion checks

Use the provisional targets from the Character Design Bible as a starting point:

| Measure | Target |
|---|---:|
| Shoulder height | 1.55 m |
| Skull top | 2.05 m |
| Antler tips | 3.05 m |
| Nose-to-rump length | about 2.35 m |
| Antler span | about 1.85 m |

These are intended proportions, not verified measurements. The generated mesh bounds and in-game comparison with the player and Zephyra must be recorded before the blockout is accepted.

## 4. Review package

The generator is expected to create:

- `thornhelm_blockout.blend` — editable Blender source scene with a reusable hero camera.
- `thornhelm_blockout.glb` — character-only review export using the project's Y-up / Z-forward contract.
- `thornhelm_blockout_hero.png` — three-quarter presentation render.
- `thornhelm_blockout_front.png` — front orthographic silhouette.
- `thornhelm_blockout_side.png` — side anatomy and leg profile.
- `thornhelm_blockout_back.png` — rear anatomy and crown spacing.
- `thornhelm_blockout_manifest.json` — measured object/material/triangle counts, output sizes and stage status.

GitHub Actions runs Blender headlessly, validates file headers and GLB structure, checks for meshes/materials/nodes, and stores the review package as a temporary artifact. A successful CI job confirms that the generator ran and produced structurally valid outputs; it does not by itself approve the art.

## 5. Acceptance checklist

- [ ] Main body reads as a stag, not a quadruped blob.
- [ ] Chest, shoulder, ribcage, waist and croup have deliberate anatomical transitions.
- [ ] Forelegs and hindlegs have different shapes and correct joint logic.
- [ ] Four cloven hooves are visible and grounded.
- [ ] Head and eyes read clearly from the hero view.
- [ ] Antler crown is recognisable from front, side and three-quarter views.
- [ ] Antler roots emerge naturally from the skull; tines do not obscure the face.
- [ ] Bark armour is localised and does not resemble a shell.
- [ ] Meshes and materials remain separate enough for sculpting, UVs and rigging.
- [ ] GLB keeps the agreed axis and scale convention.
- [ ] The Blender source opens with the intended camera and material setup.
- [ ] The character remains legible at game-camera distance.

## 6. Not part of this blockout

Final sculpting, retopology, UV layout, hand-painted albedo, baked normal/roughness maps, deformation rig, animation clips, PC/mobile LODs, abilities, VFX and Babylon runtime integration are later milestones. Do not mark any of those complete from the existence of this blockout generator.

## 7. Quality rule

Correct anatomy and silhouette outrank decorative detail. If the head, body or legs need changing, do that before adding more bark, moss, leaves or texture noise. Only after front/side/back and hero renders pass review should the base mesh proceed to high-detail sculpt and topology work.


## 8. First visual review and refinement pass

The first generated review package exposed a presentation-coordinate issue: the original review camera used Blender's default world-up convention while the creature asset contract is Y-up. The camera basis and review floor were corrected and the package regenerated. The corrected four-view set now shows the creature upright with the ground plane horizontal.

The first correctly oriented images then revealed anatomy / shape issues that automated GLB checks could not detect:

- Eyes read as protruding spheres rather than recessed, expressive cervid eyes.
- The neck-to-chest transition was too upright and tubular.
- Shoulder bark read as faceted rock chunks rather than living wood.
- Throat fur read as repeated rounded beads.
- Hooves had overly square corners.
- Coat and antler value separation needed stronger control.

A second geometry pass was authored to address these observations:

- Smaller, recessed amber eyes with upper/lower eyelid rims and brow ridges.
- A forward-leaning neck mass and longer tapered cervid muzzle.
- Smooth shoulder bark mantles with raised grain lines and slender root veins.
- Lower moss cushions seated into protected seams.
- Three tapered throat-fur plumes rather than repeated ellipsoids.
- More rounded split-hoof halves.
- Darker chestnut coat, hoof keratin and living-antler palette.

**This is an iteration in progress, not an accepted final sculpt.** The next CI package must be visually inspected again. Automated success only confirms the generator/export/structural checks. It does not prove that the character looks premium, has final anatomy, or is ready for rigging.

## 9. Next review decisions

On the second render package, review these items explicitly:

- [ ] Face expression is calm and guardian-like, not bug-eyed or toy-like.
- [ ] Eyes are integrated into the skull and have visible eyelid volume.
- [ ] The muzzle reads as a stag muzzle with a tapered bridge and clear nose plane.
- [ ] Neck slopes from the shoulder toward the head with a natural cervid profile.
- [ ] Ribcage, withers and croup read as distinct but connected anatomical masses.
- [ ] Forelegs and hindlegs retain distinct joint and muscle profiles.
- [ ] Hooves sit on the ground and the cloven split reads clearly.
- [ ] Antler bases emerge from the skull; tines remain clean and do not obscure the ears or face.
- [ ] Bark reads as fibrous wood, not faceted rock.
- [ ] Moss appears embedded in seams, not as floating green beads.
- [ ] The chest/throat coat transition reads as fur tufts, not stacked tubes.
- [ ] Silhouette remains strong from hero, front, side and rear views.

Do not begin high-detail sculpt, texture baking or rigging until this review has either passed or produced a documented correction list.


## 10. Third blockout review and fourth refinement

The third generated version passed the Blender generation, GLB structure and artifact checks. Its measured candidate geometry was 72 mesh objects, 15 material groups and 195,252 triangles. These are blockout measurements, not an accepted production LOD; the triangle count is above the art-direction LOD0 target and will require deliberate retopology and simplification.

The third visual review showed real improvement in the continuous torso-to-croup silhouette and the tapered hoof profile. It also exposed remaining visual weaknesses:

- The new leaf-mesh ears rendered as thin fins from the front and hero angles.
- The shoulder mantle still read as a separate oval armour pad.
- Moss patches appeared to sit above the surface instead of growing from sheltered seams.
- Bark grain lines were too raised and looked like claw marks from the hero view.

The fourth refinement therefore restores a thick volumetric stag ear with a visible inner surface, reduces the shoulder and upper-foreleg bark masses, lowers the raised bark grain, and seats moss patches closer to the body surface.

**Fourth render review is required before Part 2 can pass.** The current generated files remain a blockout candidate. No final sculpt, UVs, PBR maps, rig, animation or runtime integration has been accepted.


## 11. Naturalistic realism upgrade — fifth production pass

The fourth review still read as a toy-like / cartoon quadruped. The visual direction has therefore moved from basic smooth blockout toward naturalistic anatomy and material response, while retaining the wider Wildhaven premium-fantasy style.

Changes authored for the fifth candidate:

- Increased the resolution of the unified torso/neck/head remesh and added shoulder girdle, breast keel, scapula, pelvis and throat masses before blending.
- Rebuilt the legs with clearer fore-knee / rear-hock logic, thicker upper anatomy, a fetlock transition and deliberate overlap into the cloven hoof.
- Increased hoof bevel and added a darker, more varied keratin surface profile.
- Recessed and reduced the eyes, added a warm sclera, amber iris, vertical pupil, corneal catchlight and less exaggerated eyelid/brow geometry.
- Refined the muzzle and nose leather, with nostril placement and a subtle mouth line.
- Rebuilt ears as tapered anatomical forms rather than broad oval pads or flat leaf fins.
- Rebuilt the antler crown with gradual beam taper, irregular tine spacing, small asymmetries and a darker pedicle burr / growth rings. Removed floating leaf buds from the antler tips.
- Replaced flat colour-only surfaces with distinct restrained procedural PBR profiles for fur, bark, moss, antler, burr and hoof, including colour variation, roughness response and fine bump.
- Raised review render resolution and improved soft canopy / forest fill lighting with Eevee ambient occlusion.

**Important:** Procedural shader detail inside Blender is not automatically a finished GLB texture set. The glTF export must be checked for supported image-based textures, UVs and material fidelity. If the export drops procedural detail, a separate UV / bake / texture-atlas stage must be completed before any gameplay integration.

The fifth candidate has not been visually accepted until the new render package and GLB material output are inspected. Do not mark the model final, do not add it to `main`, and do not deploy it from this branch yet.
