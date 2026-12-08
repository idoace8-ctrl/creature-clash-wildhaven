# THORNHELM — CHARACTER DESIGN BIBLE V1

**Project:** CREATURE CLASH: WILDHAVEN  
**Version:** 1.0 — concept specification  
**Date:** 8 December 2026  
**Status:** Part 1 design proposal — ready for visual review; not yet approved as the final production lock  
**Branch:** `feature/thornhelm-design-bible-v1`

---

## 0. Purpose and design decision

Thornhelm is a major Nature / Earth companion: an ancient stag guardian whose body remains recognisably cervid, while selected areas have grown into living wood, root-veins and moss-covered protective plates.

**Core identity:** *The Warden of the First Grove.*

Thornhelm must read as a majestic, powerful stag from 10–20 metres away. It must not read as a deer with random leaves attached, a walking tree, a turtle-like tank, or a reskin of Zephyra.

This document is the first design gate. It defines the visual direction before any production sculpting, rigging or gameplay integration. Measurements and material targets below are starting specifications; they must be checked against the player and Zephyra in a game-scale blockout.

## 1. Art-direction contract

Thornhelm follows the existing Wildhaven art direction:

- Premium stylized fantasy, with hand-authored colour variation and tactile surfaces.
- Strong large forms first; micro-detail must never damage silhouette readability.
- Fur, bark, moss, antler and hoof must have distinct material responses.
- Warm natural key light, cool forest fill and restrained highlights.
- Personality comes from posture, gaze, breathing and small ear/tail movements.
- The model must work in the third-person over-shoulder camera, not only in a close-up render.

**Coordinate and scale contract:** 1 Blender unit = 1 metre; +Y is up; +Z is forward; hoof contact is approximately Y=0.

**Do not change:** the project's global palette, camera convention, GLB/Babylon delivery contract or mobile-first performance discipline.

## 2. Character identity

| Property | Decision |
|---|---|
| Name | Thornhelm |
| Element | Nature / Earth |
| Role | Ancient forest guardian; defensive frontline companion |
| Creature family | Stag / cervid |
| Temperament | Calm, watchful, protective; becomes forceful when threatened |
| Home region | Emerald Meadows, near the old forest edge |
| Signature | A branching living-wood antler crown and subtle root-veins |
| Visual motif | Crown canopy, rooted stance, layered natural armour |

### Personality in one sentence

Thornhelm does not rush to prove its strength; it watches, plants its hooves, and makes the ground answer for it.

### Visual storytelling

- Resting pose: weight balanced, neck relaxed, head slightly lowered but eyes attentive.
- Alert pose: ears forward, chest lifted, antlers framed clearly against the background.
- Threat pose: forelegs brace, shoulders lower, bark plates tense and root-lines become faintly visible.
- Bond pose: head dips toward the player; the eyes soften and a small leaf or seed drifts from the antlers.

## 3. Silhouette decision

Three body-direction studies were considered. These are design alternatives, not three separate creatures.

### A — The Grove Warden — recommended

Athletic, majestic stag anatomy; deep chest, strong shoulders, defined hindquarters, long but powerful legs. The antlers create a broad upward crown. Living bark is concentrated around the shoulder, upper chest and selected forelimb areas.

**Why this is the lead:** it reads immediately as a stag, feels powerful without becoming a heavy quadruped tank, and stays distinct from the retired Mossback turtle/stag hybrid.

### B — The Ancient Bulwark

A shorter, heavier body with very thick legs and more bark coverage. It would feel tank-like, but risks overlapping the old Mossback silhouette and reducing the elegance of the stag anatomy.

### C — The Swift Elder

A leaner body, longer legs and narrower crown. It would move elegantly, but risks feeling too close to Zephyra's fast companion role and may not communicate the guardian fantasy strongly enough.

**Decision:** proceed with A as the working silhouette. Keep B and C as rejected exploration directions unless later blockout tests reveal a problem.

## 4. Antler crown — three design alternatives

The antlers are Thornhelm's most important recognition feature. They must be readable as a single strong shape at gameplay distance, with individual branches becoming visible only at closer range.

### A — Crown of the First Grove — recommended

- Two large primary beams rise outward, then turn upward and slightly inward.
- Each beam divides into a small number of deliberate, tapered branches.
- One side has a subtle extra fork; overall asymmetry is controlled, not chaotic.
- Branch tips have restrained leaf buds and occasional moss, never a dense canopy.
- The central negative space frames the face instead of hiding it.

**Strength:** strongest distant silhouette; iconic, balanced and regal.

### B — Twin Sentinel Crescents

- Two cleaner crescent-shaped antlers sweep upward and inward.
- Fewer branches, thicker outer arcs and a shield-like opening around the head.
- More symmetrical and defensive.

**Strength:** compact and immediately readable; less distinctive than A.

### C — Broken Root Diadem

- One antler is taller and more branched; the other is shorter with a broken-looking fork.
- The main beams resemble weathered roots that have hardened into horn.
- A few old scars and bark seams create an ancient, battle-tested feel.

**Strength:** unusual and intimidating; risks looking damaged or unbalanced from a distance.

**Decision:** A is the recommended production direction. The final antler mesh must preserve a clean outer contour and must not intersect the ears, camera framing or head during animation.

## 5. Anatomy and proportion guide

All dimensions are **provisional blockout targets**, not measured in-game values. Compare Thornhelm with the player and Zephyra before committing to the final mesh.

| Measure | Starting target |
|---|---:|
| Shoulder height (without antlers) | 1.55 m |
| Top of skull | 2.05 m |
| Total height to antler tips | 3.05 m |
| Nose-to-rump body length | 2.35 m |
| Maximum antler span | 1.85 m |
| Approximate body width at shoulders | 0.75 m |

### Body

- Deep chest and clear ribcage volume; strong shoulder transition.
- Defined waist rather than a barrel-shaped torso.
- Powerful croup and thighs; natural deer hindquarter anatomy.
- Neck rises from the shoulder in one continuous anatomical flow.
- Fur breaks the silhouette around the chest, jaw and lower belly in controlled tufts.

### Legs and hooves

- Four anatomically readable deer legs with visible joint transitions.
- Forelegs slightly heavier than hind legs to communicate a rooted guardian stance.
- Clear knee/hock structure; no cylindrical stick legs.
- Split cloven hooves with a dark keratin material and lightly worn edges.
- Root armour may overlap selected upper-leg regions, but must not hide the joints or stop the legs from deforming.

### Head and face

- Elongated but strong cervid muzzle; not horse-like and not wolf-like.
- Broad, readable muzzle plane with dark nostrils and a natural mouth line.
- Deep-set amber eyes with visible eyelids, brow volume and a focused gaze.
- Cream-coloured muzzle and throat break up the darker face.
- Ears remain visible behind the antler bases and must be able to rotate.
- Antler pedicles must visibly emerge from the skull; antlers must not look glued onto the forehead.

### Living-wood regions

- Main bark armour: shoulder caps, upper chest edge and a small number of upper forelimb plates.
- Thin root-veins travel from the shoulder toward the chest and forelegs.
- Moss grows in sheltered seams and along selected dorsal ridges.
- A few leaves emerge from antler forks and bark seams.
- The back and flank remain predominantly fur. **No continuous shell or carapace.**

## 6. Face and expression standard

The face is the emotional anchor. It must hold up in a portrait crop and remain readable in the actual game camera.

- Iris: warm amber / honey-gold; dark pupil.
- Eye shape: alert and calm, slightly almond-shaped.
- Eyelids: modeled upper and lower lid volume; no flat black eye decal.
- Brow: subtle heavy brow that gives age and resolve without making Thornhelm angry at rest.
- Muzzle: warm dark brown nose, lighter muzzle fur, visible nostril form.
- Jaw: restrained, natural lower jaw; no exaggerated fangs.
- Expression range to support later rigging: calm, alert, exertion, impact, bond.

Avoid oversized glowing eyes, a permanently snarling mouth or a cartoon grin.

## 7. Colour palette

The primary colours are anchored to the existing Wildhaven palette. Supporting shades below are Thornhelm-specific proposals.

| Region | Colour | Hex |
|---|---|---|
| Main coat | Deep chestnut | `#76513B` |
| Coat shadow | Umber | `#3E302A` |
| Coat highlight | Warm tawny | `#B98A60` |
| Throat / muzzle | Soft ivory | `#D8C6A0` |
| Nose / hoof | Dark bark | `#302722` |
| Living bark | Root brown | `#4A3529` |
| Moss | Wildhaven Grass | `#557D45` |
| Leaf highlight | Meadow Light | `#A9B96A` |
| Deep foliage | Deep Forest | `#284D3B` |
| Eye | Sun Gold | `#F2B85C` |
| Root-vein accent | Muted spring green | `#8FAE58` |

### Colour balance

- Fur remains the dominant read.
- Bark is a strong secondary material, not full-body coverage.
- Moss and leaves are accents, not a green coat.
- Gold is concentrated in the eyes and a few small natural highlights.
- Emissive root detail is extremely restrained; it must not turn Thornhelm into a neon creature.

## 8. Surface and material direction

Target **8–10 coherent material groups maximum** for the first production model. Prefer shared atlases and authored masks over many tiny material slots.

| Surface | Intended response | Roughness target |
|---|---|---:|
| Fur | Soft, broad highlight; layered colour | 0.72–0.88 |
| Bark | Dry, fibrous, slightly worn | 0.78–0.92 |
| Moss | Soft, matte, irregular | 0.65–0.82 |
| Leaves | Waxy but not plastic | 0.55–0.78 |
| Antler wood | Dense, weathered, subtle grain | 0.58–0.78 |
| Hooves | Hard keratin, worn edges | 0.55–0.75 |
| Eyes | Glossy, clear and deep | 0.18–0.30 |

Proposed texture set: Base Color, Normal and packed ORM; Emissive only for small root-vein accents if it genuinely improves readability. High-frequency noise must not replace sculpted large forms or thoughtful colour blocking.

## 9. Back, side and front readability

### Front view

- Antler crown frames the face and leaves a clear central opening.
- Shoulder width communicates strength without making the body look square.
- Both forelegs and split hooves remain distinct.
- Face, eye line and muzzle read clearly.

### Side view

- Clear cervid profile: muzzle → neck → shoulder → ribcage → waist → croup.
- Antlers extend mostly upward and back, not straight sideways into the camera.
- Bark plates follow the shoulder anatomy rather than forming a flat shell.
- Hoof contact and leg joints are easy to read.

### Rear view

- Antlers remain a recognisable crown, not a tangled mass.
- Croup and hind legs retain natural deer anatomy.
- Back is fur-led with a restrained central ridge of bark/moss.
- The tail remains small and anatomically appropriate.

## 10. Gameplay camera and scale checks

The model is designed for the existing third-person, over-shoulder camera.

At 10–20 metres:
- The stag body, antler crown and rooted stance must remain distinct.
- Antler tips must not merge into a single noisy silhouette.
- Eyes and small leaf details may disappear at distance; that is acceptable.
- Root glow must not be required for Thornhelm to be recognisable.

At close range:
- Eye lids, muzzle, hoof split, fur transitions and bark seams should hold up.
- The antler base must feel anatomically integrated.
- No texture stretching or leaf intersections should be visible.

At blockout, compare overall height and screen occupancy with the player and Zephyra. If the crown is frequently cut off by the camera, adjust scale or camera framing before reducing the antler design to an indistinct shape.

## 11. Ability visual language — concept only

These are visual briefs for a later gameplay-design stage; they do not define damage, cooldowns or implementation.

| Ability | Visual beat |
|---|---|
| Rootguard | Thornhelm lowers its body; layered roots rise around the forelegs and shoulders like a short protective brace. |
| Briar Sweep | A broad antler sweep leaves a brief arc of leaves, dust and small thorny branches. |
| Verdant Pulse | Thornhelm stamps; a restrained ring travels through the ground and small roots/filaments emerge around the impact area. |

Every effect needs a clear start cue, main action, impact moment and fade. The player and Thornhelm's face must remain visible. Mobile effects should use fewer particles and shorter-lived elements.

## 12. Animation personality cues

Animation production belongs to later parts, but the design must leave room for these movements:

- Idle: slow chest breathing, one ear flick, occasional blink, subtle antler/neck settling.
- Walk: measured four-beat gait with visible weight transfer.
- Trot / Gallop: stronger shoulder and croup response; no floating hooves.
- Turn: head leads, shoulders and hips follow.
- Stomp: clear preparation, planted hoof, ground response and recovery.
- Rootguard: braced stance; armour/root elements open without covering the face.
- Briar Sweep: antlers have a clear attack path and do not clip through the torso.
- Bond: softened gaze and controlled head dip.
- Victory: raised head and open chest; antler crown remains inside the camera frame.

## 13. Explicit exclusions

Do not introduce these features during modeling unless the design is deliberately revised:

- Turtle shell, carapace or broad stone-plated back (Mossback overlap).
- Fox, wolf or feline body proportions (Zephyra overlap).
- Wings, multiple tails, forehead crystal or wind-feather motifs (Zephyra overlap).
- Dense leaves covering the entire body.
- Random branches that destroy the antler silhouette.
- Oversized spikes, glowing runes everywhere or high-saturation neon green.
- Photorealistic fur grooming that exceeds the project's stylized art direction.
- Large emissive areas used to hide weak anatomy.

## 14. Production handoff and technical targets

The following targets carry forward from the project art-direction guide. They are **targets, not completed or measured results**.

| Item | Target |
|---|---|
| LOD0 | 25–45k triangles |
| LOD1 | 10–18k triangles |
| LOD2 | 3–6k triangles |
| Material groups | 8–10 maximum target |
| Main texture resolution | 1K–2K atlas |
| Export | glTF 2.0 / GLB |
| Axes | +Y up, +Z forward |
| Scale | 1 Blender unit = 1 metre |
| Runtime | Babylon.js loader and animation validation |

The Thornhelm body must be modeled from an original cervid base. Do not reuse the Bake3D fox body that underlies Zephyra. Do not simply copy Zephyra's generator and replace materials.

The Blender source scene must remain editable and reopenable. The eventual GLB must embed its materials/textures and expose named animation clips through the manifest.

## 15. Part 1 acceptance gate

Part 1 is ready to pass only when all of the following are true:

- [ ] Grove Warden (silhouette A) is accepted as the body direction.
- [ ] Crown of the First Grove (antler A) is accepted, or a deliberate alternative is selected.
- [ ] Front, side and rear proportions are consistent with one design.
- [ ] Face and amber-eye identity are clear.
- [ ] Fur, bark, moss, leaf and hoof regions are visually distinct.
- [ ] Thornhelm cannot be confused with Zephyra or the old Mossback concept.
- [ ] Provisional scale works beside the player and Zephyra in a simple game-camera blockout.
- [ ] The concept does not require emissive effects to read correctly.

**Part 1 completion means the design is approved for modeling. It does not mean a Blender model, rig, animation, texture set or game asset exists.**

## 16. Source alignment

This brief follows the repository's `docs/ART_DIRECTION_V1.md` for the stylized fantasy direction, coordinate convention, camera, palette, materials and mobile budgets. It also uses the Zephyra V7.1 manifest as a quality/optimization lesson: Thornhelm is an original cervid build, not a reuse of Zephyra's Bake3D fox base, and must be measured against the project's LOD targets rather than rewarded for raw polygon count.

---

**Current recommendation:** Grove Warden silhouette A + Crown of the First Grove antlers A + chestnut/ivory coat + restrained root-bark armour. This is the baseline for the next design review, not a claim that the final model has already been made.


## 17. Research-backed forest visual quality standard

This section turns external environment-art research into a practical visual target for Thornhelm's character presentation and the nearby Emerald Meadows forest staging. It is not a commitment to rebuild the whole world in this part.

### 17.1 Desired forest identity

**Target mood:** an old-growth temperate woodland with Pacific Northwest character, translated into Wildhaven's premium stylized-fantasy language.

The forest should feel deep, mature, damp and alive. Avoid a generic bright-green park, evenly spaced tree rows, a flat carpet of grass, or an impenetrable wall of foliage.

The strongest reference ingredients are:

- Tall, aged trunks with varied thickness, taper and branching silhouettes.
- Exposed roots that cross the soil, wrap around stones and disappear back under leaf litter.
- Moss concentrated on shaded, damp-facing surfaces and in protected seams.
- Ferns, low shrubs, grasses, fallen branches and leaf litter forming several distinct ground layers.
- A canopy that creates patches of shade and controlled shafts of light rather than a uniformly bright ceiling.
- Distant tree groups that fade into atmospheric depth while the playable route remains readable.

### 17.2 Layered composition — density without a foliage wall

Build the image from depth layers, not from indiscriminate object count:

1. **Foreground:** a few large readable roots, a fallen log, fern clusters, stones and soft leaf litter. These frame the view but must not block player movement or the creature's legs.
2. **Near-midground:** hero trunks, mossy boulders, shrubs and smaller tree clusters. This layer establishes the forest's scale.
3. **Midground:** varied groups of trees and bushes with deliberate gaps. These negative spaces create depth and let the eye travel along the path.
4. **Background:** simplified tree masses and canopy silhouettes that merge into mist; do not model every distant leaf.
5. **Canopy:** overlapping but irregular crowns with visible openings for skylight and selected sun shafts.

Do not fill every gap. The scene must feel dense because the layers overlap convincingly, not because visibility is reduced to zero.

### 17.3 Forest floor and terrain

The ground must not be one repeated green texture.

- Shape subtle rises, shallow depressions, eroded path edges and gentle runoff channels.
- Break up tiling with authored clusters of leaf litter, moss, ferns, roots and small stones.
- Let roots follow terrain and reveal themselves where soil has eroded or where trunks meet the ground.
- Use large, medium and small root forms. Allow some roots to intertwine, split, merge or disappear under soil; avoid identical radial root patterns on every tree.
- Keep the main traversal corridor legible. Vegetation can frame the route but must not become collision clutter.
- Introduce damp surface variation selectively: dark soil in sheltered areas, slightly wet stones near water, drier patches where sunlight reaches the ground.

### 17.4 Tree and foliage asset quality

Every hero asset needs a readable silhouette before micro-detail.

- Create several clearly different trunk and canopy shapes; vary height, width, lean, branch structure and crown density.
- A hero tree should have a designed root flare and trunk profile, not a cylinder with a generic leaf ball.
- Shrub and fern clusters need distinct outer contours when seen against the ground or brighter background.
- Leaf cards / foliage clusters must retain a clean silhouette when many instances overlap.
- Use strong but controlled normal information and subtle value variation. Avoid noisy leaf textures and random high-contrast speckling.
- Share meshes and texture sets where appropriate, then create variation through silhouette, scale, rotation, local colour and distribution.
- Use different density rules for trees, bushes and ground cover; ground cover should respond to the larger tree and bush groupings rather than appearing as a uniform independent carpet.

### 17.5 Lighting, atmosphere and colour

The forest should have a clear visual focal point and a consistent light story.

- Use a warm directional key light filtered through canopy openings, supported by cooler forest shade.
- Place light shafts only where canopy openings and the composition justify them. Do not cover the whole scene in thick god-rays.
- Use thin, layered atmospheric haze to separate near, middle and far trees. The fog must not flatten the image or hide navigation.
- Concentrate the brightest local light around the intended focal area; keep peripheral vegetation slightly quieter.
- A restrained wet response on selected bark, moss and stone can suggest a moist forest; avoid making every surface glossy.
- Keep the greens varied: deep forest shade, moss green, sunlit leaf green and muted yellow-green. Use warm soil and bark to prevent a monochrome green scene.
- The Thornhelm silhouette and eye line must remain readable against its background. Where necessary, use a soft background value contrast rather than an artificial glowing outline.

### 17.6 Thornhelm's forest presentation

Thornhelm should be staged as the guardian of a living grove, not placed randomly in a generic clearing.

- Use one or two distinctive old trees as the environmental landmark behind or beside it.
- Frame its antler crown against a calmer patch of canopy or mist; do not let dozens of thin branches visually collide with the antler silhouette.
- Put roots, mossy stones and ferns near the hooves, but preserve a clean readable gap around the legs.
- Keep the closest foliage lower than the face and chest so the model's anatomy remains visible.
- Let the key light touch the brow, antlers and upper shoulder while the body retains soft forest fill.
- A small amount of drifting pollen, leaf motion or dust can add life; particles must not become constant screen noise.
- The character is the focal point. Forest detail must support its scale and identity, never compete with the face or antler crown.

### 17.7 Real-time and mobile constraints

The research includes workflows built for Unreal Engine 5, but Thornhelm ships through the project's Babylon.js pipeline. Do not copy engine-specific features such as Nanite, Lumen or Unreal PCG as if they were available in Babylon.js.

Translate the underlying production principles instead:

- Share reusable foliage geometry, materials and texture atlases.
- Use carefully authored LODs and distance simplification for trees, shrubs and ground cover.
- Instance repeated assets where the runtime supports it; avoid creating thousands of unique draw calls.
- Use a small number of visually distinct foliage materials rather than a large collection of nearly identical materials.
- Keep transparent leaf layers and particle counts under control, especially on Android.
- Use a clear near/mid/far representation. Distant forest masses can be much simpler than hero trees near the player.
- Measure scene cost in the actual game runtime; do not promise a frame rate from a render preview.

### 17.8 Forest environment quality gate

Before the nearby grove is accepted as Thornhelm's presentation space:

- [ ] The scene reads as an old, deep forest at first glance.
- [ ] Foreground, midground, background and canopy create clear depth.
- [ ] Trees have varied silhouettes and convincing trunk/root transitions.
- [ ] The forest floor has non-repeating layers and terrain-aware placement.
- [ ] Vegetation forms feel dense without blocking the route or turning into a wall.
- [ ] Lighting has a deliberate focal point and readable shadow structure.
- [ ] Mist separates distance without washing out colour or navigation.
- [ ] Thornhelm's antlers, face, chest and legs remain readable at gameplay distance.
- [ ] Reusable assets, LODs and instancing/draw-call strategy are checked in Babylon.js.
- [ ] A representative Android performance check is recorded before final acceptance.

## 18. External visual and technical reference research

The following sources informed the forest quality standard. They are references for principles and observation, not assets to copy.

1. **80 Level — Take a Walk in a Stylized Pacific Northwest Forest Visualized in 3D (29 July 2024).** Useful for real-forest observation, terrain and erosion-led path placement, ground foliage clusters, tree/bush negative space, foliage silhouette and controlled lighting.  
   https://80.lv/articles/take-a-walk-in-a-stylized-pacific-northwest-forest-visualized-in-3d

2. **Games Artist — Deep in the Forest (16 April 2024), John Teodoro.** Useful for a focal landmark surrounded by growth, early blockout with lighting, large/medium/small root forms, restrained sculpt detail, material breakup, wet forest highlights and readable foliage silhouettes.  
   https://gamesartist.co.uk/d_forest/

3. **Digital Developer — Artist details Nanite Assemblies vegetation workflow behind Alpine Forest in UE5 (December 2026).** Useful for a layered distribution logic in which trees influence bushes and bushes influence ground foliage, shared foliage assets, variation through structure and distribution, and fog-led atmosphere. Unreal-specific tools are not adopted as project dependencies.  
   https://www.digitaldeveloper.io/article/artist-details-nanite-assemblies-vegetation-workflow-behind-alpine-forest-in-ue5

4. **Bruneton & Neyret — Real-time Realistic Rendering and Lighting of Forests, Computer Graphics Forum (first published 20 June 2012).** Useful technical background on the challenge of rendering large forests across multiple distances and handling light/shadow interactions at different scales.  
   https://doi.org/10.1111/j.1467-8659.2012.03016.x

5. **Real-world old-growth forest observation references.** Use moss-covered trunks, exposed root systems, layered ferns and filtered canopy light as observational reference. Reinterpret the forms within Wildhaven's stylized palette rather than tracing any single photograph.  
   https://envirojustice.org.au/saving-east-gippslands-old-growth-forest/

---

**Expanded quality commitment:** every visible asset around Thornhelm — not only the creature — must have a designed silhouette, believable material response, purposeful placement and a reason to exist in the composition. Detail is added in layers and reviewed at close, gameplay and distance views. More geometry or more foliage is not automatically more quality.


## 12. Naturalistic realism refinement — production direction update

The first four blockout renders were reviewed. They proved the basic stag silhouette and crown direction, but the generated model still read too much like a toy / cartoon quadruped. That visual result does not meet the intended quality bar.

The production target is therefore refined:

**Naturalistic anatomy and material realism inside the premium-fantasy art direction.** Thornhelm should remain readable and visually authored for the game, but its anatomy, face, joints, antler growth, fur response, bark and hoof materials must follow believable natural forms. Do not pursue photorealism through noisy shaders alone; realism must begin with silhouette, proportions, volume transitions and contact.

### Required anatomy corrections

- Continuous ribcage, shoulder girdle, breast keel, waist, pelvis and croup with no primitive-looking seams.
- Forward-leaning cervid neck with a clear crest and throat plane.
- Realistic leg hierarchy: upper muscle mass, knee/carpus, cannon, hock, fetlock and grounded cloven hoof.
- Hoof and limb must overlap correctly; no floating ankle or detached foot.
- Recessed lateral eyes, real eyelid volume, understated brow, tapered muzzle, nose leather, nostrils and mouth line.
- Volumetric, tapered ears with a visible inner surface; avoid flat leaf fins or mouse-like oval paddles.
- Antlers need a believable pedicle/burr, gradual beam taper, irregular tine placement and an authored asymmetrical crown.

### Required surface language

- Coat: subtle directional variation, low-frequency colour changes, restrained fine bump and soft sheen. No plastic highlight and no noisy rock-like relief.
- Antler: aged keratin/bone variation, growth rings near the burr and subtle weathering.
- Bark: fibrous growth and shallow raised grain integrated with the shoulder contour, not detachable oval armour.
- Moss: small embedded patches in protected seams, not bright floating beads.
- Hoof: dark keratin with rounded wear edges and a clearly split toe.
- Eyes and nose: separate physically plausible roughness and specular response.

### Production gate change

The current blockout method is allowed only as a proportion / rigging guide. The naturalistic refinement pass must be judged separately from simple CI success. A valid GLB or a completed render job does not automatically mean that Thornhelm has been visually accepted. High-detail sculpt, retopology, final UVs, hand-authored texture maps and rigging remain blocked until naturalistic silhouette and anatomy pass front, side, rear, hero and gameplay-distance review.


## 13. Natural anatomy reference notes

The realistic anatomy pass uses red deer (*Cervus elaphus*) as the closest body reference while keeping Thornhelm slightly larger and more fantastical than a real stag.

Observed design cues to preserve:

- A long, coherent back line with a slight rise at the shoulders; avoid a visible break or hollow between withers and hips.
- Deep chest, substantial shoulder and rump musculature, but a waist that remains visibly narrower than the ribcage.
- A long, fine lower limb with clear fore-knee/carpus and rear hock/tarsus articulation.
- Broad, naturally spaced eyes, an elongated tapered muzzle, large lateral ears and a short tail.
- A light rump patch and a subtly paler underside can be used to improve natural coat patterning.
- The main antler beam grows from a pedicle/burr and branches at irregular intervals; tine angles should feel grown, not assembled from identical forks.
- A deer has two main weight-bearing cloven digits and smaller lateral dewclaws; the latter should sit behind and above the main hoof rather than touching the ground like a second hoof pair.

The fantasy treatment is limited to the living-wood antler accents, small bark-root growth and moss. It must not change the underlying cervid anatomy into a cartoon or a quadruped golem.

### Reference sources

- British Deer Society — Red deer species and conformation: https://bds.org.uk/information-advice/about-deer/deer-species/red-deer/
- British Deer Society — Deer hindlimb anatomy, tarsus and hock: https://bds.org.uk/wp-content/uploads/2025/05/Deer_Summer-2022.pdf
- CNRS Jean-Clottes Database — deer morphology and limb digits: https://animal-representation.cnrs.fr/s/bjc-en/page/origin-and-zoology-of-the-deer
- CRAAQ — red deer back structure, legs and feet conformation: https://www.agrireseau.net/documents/Document_112890.pdf
- Wildlife Online — red deer appearance and coat variation: https://www.wildlifeonline.me.uk/animals/article/red-deer-appearance

These references guide anatomical proportions and material cues only; they are not source 3D meshes or textures.

## 2026-12-08 — User reference review and V15 direction

The two newly supplied visual references define complementary targets:

- **Cervid anatomy reference:** retain a recognisable real-deer silhouette: elongated but compact ribcage, a modest waist taper, a sloping shoulder-to-neck transition, clear hind stifle and hock landmarks, narrow lower cannons, and connected cloven hooves. The wireframe reference also reinforces the need for clean, intentional edge flow around the torso, shoulder, joints, muzzle and antler bases.
- **Forest guardian concept reference:** introduce the fantasy identity through branching living-wood antlers, embedded root growth and a broken leaf mantle over the dorsal line and withers. Keep the animal body readable; do not cover the entire torso in foliage or replace anatomy with a tree-like shell.

### V14 visual rejection

The V14 technical build passed its automated export checks, but the render remained visually unacceptable. The scapular and gluteal masses read as spherical pads, the torso/chest appeared too inflated, the limbs lacked convincing cervid proportions, and a visible gap separated the lower pasterns from the hoof forms. Passing a mesh/texture validation is not a substitute for visual approval.

### V15 modelling changes

- Reduce the ribcage and chest volume while preserving the withers and hindquarter silhouette.
- Reduce scapular and gluteal transition masses so they blend into the torso rather than reading as round caps.
- Rework hind-leg landmarks around thigh, stifle, hock and pastern; keep the forelimb straighter through elbow, carpus and cannon.
- Extend the hoof forms upward to meet the pastern and embed the posterior dewclaws.
- Add a narrow, broken canopy of leaves along the dorsal line and restrained root growth from the crown into the neck/shoulder region.
- Keep the project coordinate contract unchanged: +Y up, +Z forward, 1 Blender unit = 1 metre.

**Review status:** V15 is a new anatomy and visual-direction candidate only. It must pass a fresh Blender render review before it can be approved for retopology, final sculpt, rigging or game integration.

## V15 visual rejection and V16 silhouette reset — 2026-12-08

V15 passed the automated technical gate (38,000 LOD0 triangles, one export mesh, 17 materials, and embedded 2K base-colour plus tangent-normal atlases), but its renders were **not visually accepted**. The repeated flat leaves read as a tiled strip, the neck/shoulder root lines appeared exposed, and the torso still looked too inflated and generic.

V16 is therefore a silhouette reset rather than another decorative pass:

- Flatten the backline and reduce the depth of the belly through an asymmetric torso cross-section.
- Remove separate scapular and gluteal ellipsoid caps entirely; let the continuous torso and limb roots carry the form.
- Replace the repeated flat leaf strip with irregular, solid, raised-vein leaf clusters in varied directions and sizes.
- Shorten and embed root growth so it follows the neck/shoulder surface instead of reading as loose wires.
- Keep the connected cloven-hoof treatment and the deer-like stifle/hock/carpus landmarks from V15.

V16 remains a review candidate. Automated success confirms that the scene, GLB and texture atlases were produced; it does not mean the creature has passed visual approval. The next gate is direct inspection of hero, front, side and rear renders against the supplied cervid anatomy and forest-guardian references.
## 2026-12-08 — V17 high-detail deer source adoption

The user explicitly authorized using a suitable existing deer / nature-creature asset. The selected anatomical base is **Grab3D — White-Tailed Deer**:

- Source page: https://grab3d.com/models/animals/deer/
- Download file: https://grab3d.com/dl/deer/deer.glb
- License: CC0 1.0 Universal. The vendor's package license waives copyright and related rights to the model, textures and images.
- Source metadata: 745,466 triangles, 4,096 px textures, dimensions 0.591 × 1.564 × 1.700 m (W × D × H).
- Source package identifies the content as AI-assisted: the base mesh and textures were generated with Meshy, then cleaned up, scaled, textured and checked in Blender.
- The source is a static deer pose with no deformation rig or animation clips. Do not represent it as rigged.
- Preserve the original high-detail source inside the editable .blend; produce a separate reduced LOD0 copy targeting approximately 38,000 triangles. Preserve the original source PBR maps on that copy.
- Add only restrained living-root and leaf-mantle elements. The natural deer silhouette, face, legs, hooves and antlers must remain visible and recognisable.
- Include the vendor's LICENSE.txt and manifest.json in the generated review artifact. Preserve the AI-assisted origin disclosure in project metadata and in any eventual platform AI-content disclosure where required.

### V17 review gate

The V17 pipeline is a base-asset adaptation experiment, not final character approval. Check the actual hero/front/side/rear renders for proportions, surface quality, the source model's antlers, the Y-up/+Z-forward orientation, ground contact and whether the guardian details look integrated. Confirm the GLB contains embedded PBR images and fits the LOD0 budget. Only after visual approval may a quadruped deformation rig, weight painting, animation, final material refinements and game-runtime integration begin.

The CC0 license permits commercial use and does not require attribution; nevertheless, keep source provenance and AI-origin notes in project records for transparency.
### Secondary animation-rig reference (not the V17 geometry source)

Vinish.dev publishes a free deer-family set under CC BY 4.0. Its Red Deer Stag / White-Tailed Deer options are lightweight (the family spans 7,146–17,969 triangles) and include Idle, Walk and Run clips on a simple node rig with a body root, head, tail, four legs and shin nodes. The exact model variant and bone hierarchy must be inspected before use.

- Candidate page: https://vinish.dev/free-3d-models/deer-elk-and-moose
- Required credit: “Red Deer Stag” by vinish.dev (https://vinish.dev/free-3d-models/), CC BY 4.0 (use the exact selected model name and its supplied credit line).
- This asset is **not** the V17 high-detail geometry source. Keep it as a potential rig/animation donor only, subject to a deformation and scale compatibility test.
- Any adaptation must retain CC BY 4.0 attribution and note modifications. Do not overwrite the high-detail deer source mesh with the lower-detail donor geometry.
## V17 review, durable backup and V18 next pass — 2026-12-08

V17 uses the Grab3D CC0 White-Tailed Deer as the anatomical source. Automated validation passed: the source mesh contains 745,466 triangles; the review export contains 44,543 triangles, preserves the source PBR maps, and includes a 79.2 MB editable Blender file. The source is static and unrigged. Its AI-assisted origin and CC0 licence are retained in the backup.

V17 hero/side/front review showed a convincing natural deer base but the generated leaf accents appeared disconnected around the chest/neck, the original antlers still lacked the intended living-wood identity, and the creature occupied too little of the review frame. V17 was therefore not accepted as final Thornhelm art.

V17 is preserved as a durable compressed development backup at `development_assets/creatures/thornhelm/v17/Thornhelm_V17_Working_Backup.zip`. The editable Blender file, GLB, source images, renders, manifest, licence and provenance are inside it. The repository contains it only on the Thornhelm development branch; it is not in the Foundation 0.8 release ZIP or the GitHub Pages runtime.

### V18 review targets

- Sample the actual dorsal surface from the imported source mesh and attach the leaf mantle there; remove the floating chest-level leaves.
- Run short root growth along the back line and wrap only the bases of the original antlers, leaving the recognisable deer anatomy visible.
- Tighten the hero and orthographic render framing so the complete model fills the review image.
- Reserve triangle budget for nature details so the optimized LOD0 stays comfortably within 25k–45k triangles.
- Keep the original high-detail deer and packed PBR source textures untouched in the editable .blend backup.

V18 remains a static, unrigged candidate. The next gates remain visual acceptance, topology/LOD review, quadruped rigging, weight painting, animation and only then separate game integration.
