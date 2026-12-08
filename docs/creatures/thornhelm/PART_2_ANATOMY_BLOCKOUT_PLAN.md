# PART 2 — THORNHELM ORIGINAL ANATOMY / BLOCKOUT PLAN

**Project:** CREATURE CLASH: WILDHAVEN  
**Status:** V12 shoulder, face, ear and surface refinement running; visual/art acceptance pending  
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


## 12. Fifth visual review — rejection and measured findings

The fifth candidate completed Blender generation and structural validation. Its manifest reported 76 mesh objects, 16 material groups and 605,216 triangles. The GLB contained 16 material definitions but **zero embedded images and zero texture references**. The fifth candidate is therefore not a usable textured game asset.

Visual review of hero, front and side views rejected the candidate for the following reasons:

- The torso and limb masses still read as separate sculptural pieces; the upper limb ends are visibly abrupt.
- The eye assembly projects from the skull and gives a toy-like expression.
- The shoulder root growth reads as detached bark armour.
- The throat tufts look like pointed dangling ornaments rather than fur.
- The ears are too broad and paddle-like in the hero view.
- Hooves still have an overly block-shaped silhouette.
- Procedural Blender shader detail does not survive the GLB export as image textures.

**Decision:** do not accept V5, do not rig it, and do not deploy it. The next iteration must correct the large forms before adding more decorative detail.

## 13. Sixth production pass — unified silhouette and base-colour atlas

The sixth candidate changes the build/export method rather than applying another layer of surface noise:

1. Fuse the ribcage, shoulders, pelvis, neck and four limbs into a single voxel-remeshed body silhouette. The editable source components remain available in the Blender source scene.
2. Relax the fused mesh so shoulder, elbow, knee and hock transitions do not terminate as visibly separate tube ends.
3. Reduce eye size and projection; place the eye assembly laterally and deeper into the skull.
4. Reduce ear width and remove the dangling pointed throat tufts. Keep living-wood growth narrow and contour-following instead of using detached plate-like pads.
5. Produce a separate export mesh, smart-unwrap it, and bake the procedural base colour into a 2K PNG atlas.
6. Connect the baked image to the exported material nodes and require the GLB to contain image and base-colour texture references.
7. Keep the source Blender materials procedural and component-editable; the atlas-ready export copy is separate.

The new workflow validation must fail when the GLB has no embedded image, even if its mesh and material JSON are otherwise structurally valid.

**V6 acceptance remains visual and technical, not automatic.** Inspect the hero, front, side and rear images. Inspect the baked atlas for seams, UV overlap and obvious stretch. Confirm that the GLB actually references the embedded image, and check its imported appearance in the target Babylon runtime before considering it gameplay-ready.

## 14. Outstanding production work after V6

- Hand-sculpted anatomical refinement and topology cleanup.
- Explicit retopology and target LOD0 reduction; the previous 605k-triangle candidate was far above the 25–45k companion target.
- Baked tangent-space normal and roughness/ORM maps.
- Hand-painted fur/bark/moss masks and controlled colour breakup.
- Correct hoof silhouette, dewclaws and final antler branch profile.
- Deformation skeleton, skin weights, idle/walk/run/turn/impact/bond clips.
- PC/mobile LODs, material consolidation and Babylon import/runtime test.

Do not mark any of these milestones complete merely because the V6 generator or its CI workflow succeeds.


## 15. Sixth visual review — technical pass, art rejection

The sixth candidate completed the Blender generation and GLB validation. Its measurable export state:

- One mesh object, 14 material slots, 167,224 triangles.
- A 2K base-colour atlas was generated and embedded in the GLB.
- The GLB contains one image and texture references from the exported material slots.
- Blender source, review renders, GLB and atlas were uploaded as the V6 artifact.

The sixth candidate is **not visually accepted**. Review of hero, front, side and rear views found:

- The neck and chest remain overly round and upright; the silhouette reads as a toy deer.
- Eyes and nose still project like small decorative objects instead of sitting naturally in the skull and muzzle.
- Shoulder and croup transitions retain hard-looking shelves and seams.
- The antlers remain too clean and evenly arranged for living rootwood.
- The main coat is too pale under the review lighting.
- The export mesh is still far above the 25–45k triangle LOD0 target.

**Positive technical result:** the base-colour atlas is now embedded and referenced by the GLB. This fixes the V5 procedural-material export gap, but it does not prove that texture seams, material roughness or runtime appearance are final.

## 16. Seventh production pass — anatomy, crown and LOD0

The seventh candidate changes the large forms and export budget:

- Reprofile the torso for a deeper ribcage, tighter waist and stronger croup.
- Reduce and angle the neck masses so the silhouette flows forward from the withers.
- Refine shoulder, pelvis and limb overlap before the unified remesh.
- Darken the chestnut coat and antler wood, reduce excessive bump and lower review-light intensity.
- Recess the eye assembly further, shorten/flatten the nose leather and sweep the ears outward/upward.
- Replace the simple mirrored antler silhouette with uneven tine spacing, secondary branchlets and a small number of restrained leaf accents.
- Make the shoulder rootwood follow the shoulder contour instead of hanging as a narrow decorative strip.
- After the 2K base-colour bake, decimate the export duplicate toward the companion LOD0 target of 25–45k triangles.

The CI workflow now validates the new stage name, requires an embedded base-colour image, and rejects the export if its triangle count is outside the agreed LOD0 range.

**V7 remains a review candidate only.** A successful generation and budget check still cannot approve the model. The hero/front/side/rear silhouettes must be inspected, followed by a Babylon import test for material and texture fidelity.


## 17. Seventh visual review — LOD0 pass, anatomy still rejected

The seventh candidate completed generation, GLB validation and artifact upload. The measured export was:

- 39,702 triangles, within the 25–45k companion LOD0 budget.
- One mesh object and 14 material slots.
- One embedded 2K base-colour image referenced by the exported materials.
- Editable Blender source, four review views, GLB and the atlas included in the artifact.

The seventh candidate is **not visually accepted**. The main improvements were a darker chestnut coat, a more irregular antler crown and a valid LOD0-sized export. The remaining visible problems were:

- Shoulder root branches protruded like separate spikes or armour fins.
- The head still read too much like a generic dog-like quadruped instead of a stag.
- The neck/chest area still felt too rounded and upright.
- Hooves still read as small block-shaped feet.

**Decision:** preserve the LOD0 and base-colour bake pipeline, but remove the exaggerated shoulder ornaments and revise the face/hoof shapes before adding more decorative nature details.

## 18. Eighth production pass — organic head and hoof refinement

The eighth candidate makes a narrower set of corrections:

- Reduce the final body/limb smoothing pass to retain anatomical planes and muscle transitions.
- Slim and angle the neck, shorten and widen the muzzle bridge, and broaden the cheek/jaw transition.
- Recess the eye assembly further into the skull.
- Reshape the cloven hoof halves with a fuller, more oval plan profile and stronger rounded bevel.
- Remove the large exposed shoulder-root mantle and leave only shallow root-grain lines embedded in the coat surface.
- Remove the small bright antler leaf decorations until the crown shape itself is approved.
- Preserve the baked 2K base-colour atlas and the 25–45k LOD0 triangle requirement.

**V8 remains a review candidate.** Inspect the new views for a clearer stag head, less rounded neck, unobtrusive shoulder roots, and recognisable cloven hooves. Do not proceed to rigging, animation or deployment on CI success alone.


## 19. Eighth visual review — technical pass, anatomy still rejected

The eighth candidate completed generation, GLB validation and artifact upload. Its export remained inside the companion LOD0 budget at 39,160 triangles and retained the embedded 2K base-colour atlas.

The V8 render was **not visually accepted**:

- The recessed eye placement became too deep; the visible eye and guardian expression were nearly lost.
- The skull and muzzle still read as a generic toy-like quadruped rather than a recognisable stag.
- The neck and chest retained an overly rounded, stacked-volume appearance.
- The leg-to-body connections still showed hard horizontal shelves.
- The hoof silhouette remained too block-like despite the bevel adjustment.

**Decision:** keep the successful texture/LOD0 export process, but replace the torso–neck–skull construction method. Do not add further bark or decorative detail before the main anatomy reads correctly.

## 20. Ninth production pass — lofted anatomy fusion

V9 replaces the stacked head/neck ellipsoids with cross-section lofts:

1. A continuous torso loft defines ribcage, waist and croup.
2. A separate sloping neck loft is fused into the torso.
3. A cervid skull-to-muzzle loft gives the head a continuous profile.
4. The cheek, jaw and muzzle accents are kept small and are remeshed into the unified core.
5. The core is fused with all four limbs and given a controlled relaxation pass to soften shoulder and joint transitions.
6. The eye placement is brought forward enough to retain a readable amber gaze while remaining inside the skull silhouette.
7. Large shoulder roots and antler leaf ornaments remain removed until the anatomical silhouette passes review.
8. The baked 2K base-colour atlas and post-bake LOD0 decimation pipeline are retained.

The V9 gate remains visual and technical: inspect all four review views, confirm the stag profile and eye expression, then validate the GLB's embedded atlas and 25–45k triangle export. A successful CI run is not an art approval.


## 21. Ninth visual review — anatomy improved, limb junctions rejected

The ninth candidate completed Blender generation, GLB validation and artifact upload. The measured package contains:

- One export mesh with 33,108 triangles, within the 25–45k LOD0 target.
- A 2K base-colour atlas connected to the exported materials.
- A continuous lofted torso, sloping neck and skull/muzzle core.
- Four review renders and the editable Blender source.

V9 is a real anatomical improvement over V8: the neck and head read as one sloping form, and the amber eye is visible in the three-quarter view. It is still **not visually accepted**:

- The tops of the forelimbs and hindlimbs form obvious horizontal shelves where their tube roots meet the torso.
- The shoulder and croup appear to have hard cut planes instead of organic muscle transitions.
- The head is cleaner but still too smooth and lacks the layered facial planes and fur breakup of the concept.
- The cloven hooves still need a more natural keratin silhouette.

The V9 side and rear views made the leg-root issue especially clear. The upper limb tube stations begin too far outside the torso, so the remesh preserves a visible shelf instead of letting the leg emerge from the lower chest and pelvis.

## 22. Tenth production pass — deep limb-root integration

V10 keeps the V9 lofted torso/neck/skull and 2K/LOD0 pipeline, but changes where the limbs begin:

- Forelimb roots start deeper inside the chest/shoulder volume, then move outward and down as they emerge.
- Hindlimb roots start inside the pelvis and transition into the hock/cannon profile below the croup.
- Upper root radii are slightly reduced to prevent a wide horizontal ring from protruding beyond the torso surface.
- The fused torso/leg remesh remains responsible for making the attachment continuous.
- The export still must contain an embedded 2K base-colour image and remain between 25k and 45k triangles.

**V10 review focus:** no horizontal shelf at the upper front or rear legs in side/front/rear views. Keep the V9 improvements to the long neck, continuous skull/muzzle and visible inset eye. Do not add bark armour until the four leg junctions pass.


## 23. Tenth production run — export gate failure

The V10 generator completed and produced its review outputs, but the workflow rejected the export before artifact publication. The manifest recorded **9,120 triangles**, below the required 25k–45k LOD0 range.

The failure was caused by a fixed 0.24 decimation ratio being applied to a mesh that had already been reduced during an earlier stage. The texture checks passed far enough for the workflow to reach the triangle-budget assertion; the art review was not performed because the artifact was not uploaded.

**Decision:** retain the V10 geometry direction and both baked atlas maps, but replace the fixed ratio with adaptive LOD reduction. The detailed mesh is measured immediately before reduction. If it is already within 25k–45k, no further decimation is applied. If it exceeds 45k, it is reduced toward 38k. If it is below 25k, generation fails with an explicit diagnostic rather than silently exporting an under-budget mesh.

## 24. Eleventh production pass — adaptive LOD0 validation

V11 introduces the adaptive triangle-budget rule and records the source triangle count, final LOD0 count and actual reduction ratio in the manifest. The workflow retains checks for the embedded 2K base-colour and tangent-normal maps, the expected material groups, the Y-up/Z-forward contract, and the 25k–45k triangle target.

The upload step now runs even when validation fails, so a failed review build can still provide renders and source files for diagnosis when generation itself completed.

**V11 is not visually accepted yet.** The next review must inspect hero/front/side/rear images, verify the shoulder and croup transitions, confirm that the stag head and eyes read naturally, inspect both atlas images, and test the GLB in the Babylon runtime. Rigging, animation and deployment remain blocked until those checks pass.


## 25. Eleventh preview review — face readability still blocked

The partial V11 preview package contains hero, front and side renders plus both 2K atlas images. The Blender job was cancelled by a subsequent source push before the rear render, GLB, Blender scene and manifest were finished, so this is a **preview-only review**, not a completed V11 export.

What improved in the preview:
- The torso-to-limb transition is more continuous than the V6 blockout.
- The chestnut coat and branch-like antler silhouette are closer to the intended forest-warden direction.
- The rear leg profile now has a clearer hock bend.

What remains visibly wrong:
- From the front view, the eyes disappear into the skull; the head has almost no readable expression.
- The muzzle and nose read as a blank rounded end rather than a cervid nose plane with visible nostrils.
- The chest and neck remain smooth and bulbous, with insufficient layered fur breakup.
- The cloven hoof halves still read as small block-like feet.
- The shoulder root accents remain thin, visibly separate strips instead of integrated bark grain.
- The preview's dewclaw position is not accepted. A later source change corrects hoof forward orientation and moves dewclaws toward the posterior heel; this must be rechecked in the next complete render set.

**Next anatomy pass:** relocate the eyes to the lateral skull surface so they remain visible in three-quarter and front views; move the nose leather and nostrils to the actual muzzle tip; define the lower muzzle and mouth line; refine the rounded hoof toe profile and verify the posterior dewclaws; add restrained layered chest fur only after the face reads clearly.

The current candidate remains **not visually accepted**. No rigging, animation or main-branch integration is allowed yet.


## 25. Eleventh production pass — adaptive LOD0 and dual-atlas technical pass

The V11 candidate completed generation and all structural validation:

- One unified export mesh.
- 38,000 triangles, within the required 25–45k companion LOD0 budget.
- 13 material groups.
- One embedded 2K base-colour atlas and one embedded 2K tangent-normal atlas.
- 13 base-colour bindings and 13 tangent-normal bindings in the GLB.
- The detailed source measured 213,400 triangles and was reduced once using an adaptive ratio of 0.178069.

**Visual acceptance was not granted.** The render showed detached-looking shoulder/croup masses, tiny or invisible eyes, thin ears and overly mottled fur. Green moss points read as dots rather than growth. The hoof orientation and posterior dewclaw positions were corrected in the follow-up branch commit and require review in the next complete render package.

## 26. Twelfth production pass — shoulder, face, ear and surface cleanup

V12 focuses on the defects visible in V11:

- Remove the four separate scapular/gluteal ellipsoid additions that produced hard shoulder and croup plates. Preserve body mass through the continuous torso loft and buried limb roots.
- Move the amber eye assembly to the lateral skull surface so the gaze is visible in three-quarter and side views without using oversized protruding globes.
- Replace narrow tube-like ears with volumetric oval deer ears and a restrained inner-ear surface.
- Remove isolated moss beads and back dots until the underlying anatomy is accepted. Keep only fine embedded shoulder root grain.
- Reduce large cloudy fur colour patches by using finer, lower-contrast colour noise and weaker bump.
- Preserve the V11 adaptive LOD0 logic and both packed 2K texture maps.

**V12 remains a candidate.** Review all four views, then parse the GLB to confirm one mesh, 25–45k triangles, embedded albedo/normal images and matching material bindings. Do not rig, animate or deploy until the face, shoulder transitions, ears and body silhouette pass visual review.

## 27. Thirteenth production pass — athletic cervid silhouette and hoof refinement

V13 addresses the defects that remained visible in V12:

- Reduce the round, barrel-like torso by tightening the loin and croup while preserving a deep but athletic ribcage.
- Slim the sloping neck and extend the skull-to-muzzle loft so the front of the face terminates in a narrow cervid muzzle rather than a round button.
- Narrow the outer and inner ear volumes so the ears read as tapered deer ears, not flat oval paddles.
- Reprofile forelimb and hindlimb stations to make shoulder, elbow, thigh, stifle and hock transitions read more clearly while keeping the distal cannon bones slim.
- Replace bevelled polygon hoof blocks with smooth multi-ring keratin forms; keep the two cloven halves separate and the paired dewclaws small and posterior.
- Preserve the V11/V12 source-versus-export separation, embedded 2K base-colour and tangent-normal atlases, and adaptive 25k–45k LOD0 export gate.

**V13 acceptance remains visual and technical.** Inspect the hero, front, side and rear views for a recognisable athletic stag profile, an extended muzzle, tapered ears, jointed limbs and non-blocky cloven hooves. Check both atlas images and their GLB texture bindings, confirm all hooves face +Z, and verify the LOD0 triangle budget. A successful CI run is not visual approval; keep rigging, animation and deployment blocked until the anatomy is accepted.

## 28. Fourteenth production pass — limb roots, ears and hoof forms

V14 keeps the V13 torso and muzzle direction but targets the parts that still read as constructed primitives:

- Push the forelimb and hindlimb roots further inside the ribcage and pelvis, and reduce the upper radii so the shoulder and thigh emerge from the body without round caps.
- Keep the lower cannon bones slim and preserve the forelimb elbow and hindlimb stifle/hock bends.
- Replace elongated oval ear volumes with tapered swept forms and a narrow inner-ear fold.
- Reduce the dewclaws so they sit high and posterior instead of reading as black beads beside the hoof.
- Build each half-hoof from multiple smooth cross-section rings, maintaining a clear cloven split and a broader ground-contact sole.
- Remove shoulder bark decoration during this review; it returns only after the clean animal silhouette passes.
- Retain the source Blender components, export duplicate, 2K base-colour and tangent-normal maps, and adaptive LOD0 export target.

**V14 review gate:** inspect the front and side views especially for round shoulder caps, flat ear paddles, exposed dewclaw beads and square hoof blocks. Confirm the stag silhouette remains athletic and that the GLB retains both atlas maps and 25k–45k triangles. V14 is a candidate only; visual acceptance is still required before sculpt polish, rigging, animation or deployment.


## 15. Sixth visual review — technical pass, art rejection

The V6 workflow completed successfully and produced an editable Blender scene, a one-mesh GLB and a 2K base-colour atlas. Direct inspection confirmed that the GLB contains one mesh, 14 material definitions, one embedded PNG image, 14 texture references and base-colour texture references on all 14 materials.

The V6 hero/front/side renders nevertheless remain below the required art bar:

- The fused torso still has visible horizontal / abrupt transitions at the shoulder and hindquarter.
- The chest and neck read as oversized smooth masses rather than a natural cervid muscle chain.
- The eyes remain too exposed from the front and read as toy-like.
- Hoof halves have a blunt, squared silhouette.
- Shoulder bark accents still read as detached vertical ornaments.
- The overall body remains too generic and does not yet communicate the premium guardian character.

**Decision:** V6 passes the first texture-export gate but fails visual acceptance. It is not approved for rigging, runtime integration or deployment.

## 16. Seventh refinement — anatomy and hoof pass

Changes authored for the next candidate:

- Added scapular and gluteal muscle masses into the final body fusion, so the shoulder and pelvis have actual underlying volume rather than relying on the outer bark accents.
- Adjusted ribcage stations for a stronger chest and a more deliberate waist taper.
- Reduced eye projection and moved the visible eye assembly inward.
- Shortened and rounded the cloven hoof halves, adding a smoothing pass to reduce the block-like profile.
- Removed the detached shoulder bark slabs and replaced them with thinner contour-following root veins and smaller sheltered moss.
- Added a restrained pale rump marking to help the rear silhouette read more like a cervid.

The V7 candidate still requires a fresh Blender run, review renders, GLB/atlas validation and direct visual inspection. These code changes alone do not establish an improved model.
