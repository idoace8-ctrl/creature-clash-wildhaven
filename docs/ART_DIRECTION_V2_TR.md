# WILDHAVEN — ART DIRECTION V2
**Visual target:** Premium stylized 3D creature-adventure; original identity, not a Pokémon asset imitation.
**Primary scene:** Emerald Meadows — the first 10–15 minute playable region.

## Visual pillars
1. **Readable silhouettes:** player, companion, enemies, interactables and route edges must remain identifiable on a small phone screen.
2. **Layered depth:** foreground foliage, playable midground, river/landmark layer and distant ridge silhouette.
3. **Warm/cool color story:** sun-warmed meadow greens and amber earth; cool turquoise river and wind crystals; controlled gold highlights for points of interest.
4. **Hand-authored character identity:** clear face, expressive eyes, distinct anatomy, recognizable elemental motifs; no featureless primitive blobs.
5. **Premium restraint:** VFX must explain actions and never obscure the creature or enemy.

## Emerald Meadows composition
- Keep the playable centre and main route uncluttered; never place tall props inside the player spawn or encounter lanes.
- Use a readable S-curve trail to pull the eye from spawn toward the Forgotten Observatory.
- Whispering River is a cool-color landmark with broken shorelines, stones, reeds/ferns and visible glints.
- Distant ridge silhouettes frame the clearing and hide the hard square map edge.
- Add layered vegetation: canopy trees, shrubs, fern rosettes, flower patches, mushrooms, grass, fallen trunks and cairns.
- Repeat lantern/cairn language as navigation breadcrumbs, not as random decoration.
- Use intentional empty space around combat arenas and interactable landmarks.

## Zephyra character direction
- Silhouette: agile four-legged wind creature, long ears, expressive head, three wind tails and glider fins.
- Face is the emotional focal point: large readable eyes, muzzle, brow/cheek accents.
- Fur colors are warm sand/cinnamon/cream; wind surfaces are turquoise/cyan; crystal accents are sparse.
- V2 geometry accents are weighted to the existing armature. These improve silhouette readability but do not replace high-resolution sculpting, retopology, hand-painted PBR textures or professional facial rigging.
- Required runtime animations: Idle, Walk, Sprint, Glide, Bond. Every clip must be checked for foot sliding, clipping and root motion consistency.

## VFX language
- Wind: thin curved ribbons, soft cyan motes, directional leaf/feather streaks.
- Bond: circular rune, orbiting motes, warm gold centre and restrained pulse.
- Healing: soft green/cyan upward motes and a short ground bloom.
- Water attack: readable arc/projectile, splash ring and short-lived droplets.
- Damage: short impact flash and controlled hit reaction; no full-screen white flash.
- All particles need pooled runtime implementation, lifetime caps and reduced mobile preset.

## Lighting and post
- Warm directional key light, cool river-side fill and restrained rim light.
- Preserve texture and face detail; avoid excessive bloom, overexposure and flat ambient wash.
- Mobile runtime target: baked/static lighting where possible, one main dynamic shadow caster, low-cost fog, no expensive real-time refraction.
- Color grading must keep grass green rather than neon, skin/fur warm and water distinct.

## Mobile HUD direction (runtime implementation, not Blender export)
- Remove overlapping cards and text; never place panels over the creature's face or central encounter space.
- Left thumb zone: one large joystick with a clear thumb cap and subtle ring.
- Right thumb zone: primary attack and two ability buttons with distinct icons, pressed states and cooldown arcs.
- Top-left: compact creature/team status, no paragraph-sized copy.
- Top-right: pause/settings and encounter objective.
- Bottom edge: zone name / contextual prompt only.
- Minimum comfortable touch target 48 dp; maintain safe-area padding; portrait and landscape layouts must be separately tested.
- Use opaque-enough backing plates and strong contrast; avoid glass blur that makes labels illegible.

## Quality gates
- Preview renders must include: aerial map, gameplay-height vista, Zephyra hero close-up, VFX close-ups.
- GLB import test must verify transforms, materials, normals, textures, node names, skin and animation clips.
- Runtime integration test must verify camera framing, ground contact, collider placement, nav/encounter clearances and mobile draw calls.
- Android tests must cover entry-level and mid-range hardware, 20-minute thermal session, touch overlap, and readable HUD.
- No Art V2 asset replaces live game files until the visual review and runtime gates pass.

## V2 deliverables
- Editable Blender source .blend.
- Environment GLB, Zephyra GLB and separate wind/bond VFX GLBs.
- Overview and hero preview PNGs.
- Manifest with node/mesh/material/skin/animation counts, sizes, collision data and validation warnings.
- This is a detailed visual upgrade pass, not a claim that every art item is final AAA-quality.
