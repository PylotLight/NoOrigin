# No Origin — Bloodshot visual development v1

Original cinematic and look-development studies created for No Origin during the jam period
on 2 January 2027 (AEDT). **Not production gameplay or final artwork**. This branch is deliberately
additive: the game runtime and current playable code are untouched. Use these to compare
framing, object complexity, materials and lighting, not to judge in-game frame rate.

## Inspect the results

| Study | Output | What it establishes |
|---|---|---|
| Village/refuge | [4-shot surface board](storyboard/no-origin-surface-board.png) | High-angle layout, bridge crossing, ruby ward and a matched-view blue-hour lighting comparison |
| The Weeping Gate | [3-shot character board](storyboard/no-origin-character-board.png) | Native procedural character, coat and scarf, modeled lantern, dungeon depth and portrait |
| Intro sequence | [14-second silent storyboard](storyboard/no-origin-intro-storyboard.mp4) | Seven actual rendered shots, two-second holds; not real-time animation |
| Material study | [studio](reliquary/frames/reliquary-polished.png), [shrine](reliquary/frames/reliquary-shrine.png), [3-second orbit](reliquary/frames/ember-reliquary-orbit.mp4) | Bronze ornament, gemstone material and physically based lighting |
| Art direction | [village concept](reference/village-concept.png), [dungeon concept](reference/dungeon-concept.png) | Original concept mockups that communicate desired cel-shaded detail; **not** Bloodshot-rendered or gameplay screenshots |

The seven full-resolution 768×432 frames are under [surface/frames](surface/frames/) and
[dungeon/frames](dungeon/frames/). Final surface: 112 spp, 5 denoise passes, 73 mesh groups,
344,074 triangles, 918,776 vertices as reported by the importer. Final dungeon: 96 spp, 5 denoise
passes, 15 mesh groups, 208,336 triangles, 155,450 vertices. Actual native Linux Bloodshot CPU
path tracing; software Vulkan hosted the app. Exact receipts under [verification](verification/).
Render sequences took about 219 and 102 seconds respectively when running concurrently; these
are **not** benchmarks for hardware-accelerated Mac or WebGPU. Offline scene complexity is not
a runtime budget.

## Source and exact recreation

- [Surface source](surface/source/README.md): Blender 4.3.2/Python mesh generator creates original geometry
  and baked albedo textures, exports GLB. The film uses Bloodshot for all actual rendering and lighting.
  Exact original GLB is **losslessly archived** under [model](surface/model/) as consecutive gzip parts.
  From `surface/source`, run `python3 ../model/restore_model.py village.glb` to restore and verify it before
  using the documented Bloodshot commands. The parts are ordinary Git files; no LFS/download service needed.
  `blender -b --factory-startup --python build_village.py` regenerates geometry and textures independently.
- [Dungeon source](dungeon/source/README-dungeon.md): all character and dungeon meshes are authored directly
  in Blood. No skeleton or production-grade animation claim.
- [Reliquary source](reliquary/source/README.md): two procedural material films, one at a time due to their shared namespace.
- [Storyboard assembly](storyboard/README.md) reconstructs the contact sheets and silent reel from native PNGs.
- The [quality roadmap](../../../docs/VISUAL_QUALITY_ROADMAP.md) defines the next art and engineering gates; [Bloodshot quality research](../../../docs/BLOODSHOT_QUALITY_RESEARCH.md) links actual high-quality community examples, tagged rendering guides, and a Mac calibration procedure.

Bloodshot **v0.1.2**, commit `51d990d40acee1a1f05b49c5e3b9806cad23548a`, pinned Blood compiler 0.0.23.
The separate gameplay engine candidate Bones v0.11.0 uses Blood 0.0.28. These source environments must
remain separate. Do not import Bloodshot's compiler or renderer into the runtime. See the pinned
[Bloodshot release](https://github.com/anomalyco/bloodshot/releases/tag/v0.1.2) and
[setup guide](https://github.com/anomalyco/bloodshot/blob/v0.1.2/docs/setup.md) for the native toolchain.
Mac hardware ray tracing and engine asset parity still need measurement.

## Provenance and integration boundary

All scene code and GLB geometry are original, procedural assets made for this jam, with no downloaded
models or textures. The two concept mockups are original AI-assisted visual references from our earlier
concept discussion, not game textures or rendered evidence. No licensed reference-game art was used.
Renders and source stay under this experimental directory and are not automatically included in game
builds. Do not ship this batched GLB directly as production: separate modular reusable meshes, real
collision, UVs/painted materials, LODs, animations, and correct GPU lighting are required first.
