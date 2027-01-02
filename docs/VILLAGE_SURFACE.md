# Orravel → Vessan → Nereth

Scene ID: `orravel` (`orravel.scene`). Display name: Orravel. The forest is Vessan, and the cave is Nereth. The surface is an actual Bones level, not the court test arena and not a static illustration. The authored prototype preserves the same equipment and effects registry so the ordinary player controller can enter and exit it.

![Actual native terrain overview, without the gameplay character or custom cel shader](renders/orravel-terrain-overview.jpg)

[Previous flatter scene at the same native-view camera](renders/orravel-village-overview.jpg).

## Layout and route

The opening cottage clearing gives way to a cobbled lane, then a less regular stone forest trail. The player can follow it north to the hill cave. Four native timber/nordic/stone buildings sit outside the central route; a visible herb stock beside the lane, village hearth and Maren/Pell anchors establish the safe home area. At the forest edge, sparse handmade pines and two seeded native woodland groves frame the path, with a third grove behind the cave. Low paired stone waymarks lead toward a rock mound incorporating a real architectural arch and closed timber/iron door.

The revised land is an actual **100 m native Bones heightfield (201×201, 0.5m spacing)**, seed 220, relief 10m, scale 25m, with a small 8m-radius clearing centered at (0,0,7). The path physically rises from 0m to 6.475m at Nereth’s approach; adjacent hills crest several metres higher. The four buildings settle onto ground, lamps and resident/gate/spawn anchors follow the sampled terrain, and native paths, cover, collision and ground queries remain authoritative. Five original layered bedrock cliffs on the shoulders are static solid shapes. No decorative invisible corridor collider. Tall trees sit outside the deliberate camera corridor. The existing court arena remains a development fixture.

| Stable entity | Position (metres x,y,z) | Purpose |
|---|---|---|
| `start` | 0,0.14,12 | player spawn, faces cave (-z) |
| `return` | 0,6.330,-21.4 | return spawn, faces village (+z) |
| `hearth_anchor` | -2.65,0,5.15 | actual visible hearth model |
| `maren_anchor` | -2.3,0,6.5 | non-blocking resident placement |
| `pell_anchor` | 2.8,0.382,-4.7 | non-blocking resident placement |
| `stock` | 2.5,0,6.15 | visible plant stock for the existing gather demo |
| `dungeon_gate` | 0,6.475,-22.55 | reachable non-solid goal and gameplay interaction anchor |
| `cave_door` | 0,6.97,-25.24 | actual solid, closed door behind the approach |

Three optional workshop practice fixtures beside, not across, the lane: a 0.22m ordinary walk-up step, 0.62m timber crate and 0.80m taller crate, named `practice_step`, `practice_crate`, `practice_high` at x=4.1, 5.45, 6.85 respectively, z=3.1. These are collision-bearing and have authored flat tops; climbing interaction is a separate controller feature.

The gate marker is intentionally two-and-a-half metres in front of the closed door's plane; root gameplay must check distance to the anchor, not demand walking through the solid door. The path has no physical obstruction at x=0 between arrival and gate. The old staff model is registered under hidden `staff_stock`; the gather demo finds the visible `stock` by its name.

## Art and lighting

The terrain pass adds `village_cliff.txt` (broken geological strata), and `village_practice_crate.txt` (parametric board-and-lid storage). Other original recipes: `village_pine.txt` (asymmetric tiered needle boughs), `village_cave.txt` (irregular slate mass/lichen), `village_door.txt` (shaped timber panels, iron banding, ring pull and ward), `village_hearth.txt` (stone/log/coals), `village_waymark.txt` (low engraved stone). Reuses the existing original shrine arch and brazier GLBs, rubble and fern recipes. No external models/textures downloaded. Native house geometry and woodland are from the pinned Bones engine.

Night uses an explicit negative sun angle, moonlit sky and blue distant fog, warmer local lamps, two shadow-requesting local lights only. The live `beacon_flame` anchors are taught with `play=no` and the game's owning effect manager must start/stop them as levels change. The scene deliberately names no new baked light probes; no BGI was fabricated. Lighting/performance on the target Mac and WebGPU require actual game capture, especially the night exposure and tree occlusion.

## Verification

The baseline flat version’s pinned `bones scene check` reported **0 errors** (18 advisory AABB/hidden stock warnings; stone arch and door deliberately nest in the cave mound and inherited weapon assets remain buried as the court registry expects). The authored map is available as [a real scene layout](renders/village-layout.png). It is not a rendering. The actual `kit.Ground.open` scene test loads the assets and uses its physical world. The elevated version checks actual arrival/return/gate heights, native triangle normals on the road, 0.5m sampled slope and shin/waist/head clearance with collision rays, a real native Character capsule climbing the whole route, and physical rays to inspect the optional workshop practice tops. It also checks all landmarks and the full courtyard equipment/sound/FX registry. This is a walkability gate rather than a certification of final visual quality or navigation for every point in the outer forest.

Run the existing pinned checks:

```sh
sh tools/court.sh check
```

The ordinary title **Begin** opens this scene. The gate requires proximity: press E or Enter near the cave approach; Enter away from it leaves the game in the village. The first Nereth room has an E return marker, which returns to the village-side approach with the same pack. This does not yet provide all the physical room exits or story quest logic described in the intro roadmap; Maren and Pell now have real routines, paths, distinct activity poses and branching conversations ([residents](ORRAVEL_RESIDENTS.md)); they are not yet production quest NPCs. The hearth is lit for the presentation pass, rather than the future First Light quest's cold state.

```sh
sh tools/court.sh play                              # title then Orravel
NOORIGIN_VILLAGE=1 KIT_MENU=play sh tools/court.sh play # start immediately in Orravel
KIT_MENU=play sh tools/court.sh play                # original test court
COURT_CAST=1 sh tools/court.sh play                 # optional wardrobe lab
```

### Integrated traversal verification

The initial opening source passed 76 pure simulation/content tests and 67 native game tests (143 total), with 108 recipes parsed, on Blood 0.0.28 / Bones v0.11.0. `tests/village_gate.txt` ran through the real game executable (625 deterministic input frames, Linux, drawing disabled). Initial Enter at spawn logged **gate out of reach**; W+D+Shift traversed the full lane, E opened the cave and loaded all 19 narthex entities with its two-cascade probe volume; a second E returned to the village with 69 retained entities (zero rebuilt). Both residents adopted the corrected GLBs. Actual gameplay graphics at the village camera, audio playback, device performance and the future quest loop remain separate gates. The overview image is a standalone actual native scene viewer capture, not the gameplay camera or a benchmark.

To reproduce the traversal on a configured machine:

```sh
NOORIGIN_VILLAGE=1 KIT_MENU=play BONES_HEADLESS=1 BONES_DRAW=0 \
  BONES_FRAMES=625 BONES_SCRIPT="$PWD/tests/village_gate.txt" sh tools/court.sh play
```

Final WebGPU export built successfully using pinned Blood/Bones and LLVM/LLD 23.1.9; the 15 checked title, village, fire, character and shader assets matched their sources byte-for-byte. Actual browser execution and Mac Metal/GI rebakes are not verified.

### Elevated terrain evidence

The native scene-view camera is held to the baseline eye and target. The updated picture visibly rises from the cottage clearing to Nereth, with higher rocky shoulders. The native scene viewer reported 77/77 things, 17 plants and 13 trunks (5.161 seconds load on cloud software GPU; not frame time). The root independently ran the existing 625-frame actual game replay with the elevated terrain: arrival gate was out of reach, the courier climbed to the cave, E loaded the 19-entity narthex, and E returned to the 77 retained village entities with zero rebuilt. This verifies the real terrain walk and return, not a teleport over a rendered mesh.
