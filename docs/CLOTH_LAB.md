# Live mantle — isolated wardrobe physics POC

The pinned Bones v0.11.0 cloth package (XPBD) is used directly. This is an optional simulated outer layer on Ash's existing rig, not an imported animated GLB or a skeletal spring fake.

- **X** toggles a live mantle; **C** selects/removes the existing fitted cloak. The two modes are exclusive. X removes any currently fitted cloak before mounting the cloth.
- 15 × 14 author-defined rest points follow the adopted character scale. A collar row is pinned to the current chest bone; 11 moving capsule collisions approximate the torso, arms and legs. The surface is solved at the normal 60 Hz game tick, including shear, bending and self-collision.
- Render interpolation and Phong subdivision happen in Bones. The resulting per-vertex normal/UV skin passes through the same cel-lit batch as the hero, with a two-sided rough indigo fabric and warm embroidered edge.
- Respawns, room transitions, wardrobe toggles and large teleports clear the prior cloth state. It does not affect the player capsule or gameplay physics.
- Body capsule dimensions are approximate. The small floor box is a diagnostic collision, not a room mesh collision system. Long robes, skirts, multi-layer garments, sword interactions, wall collisions, independent NPC sim, distance LOD and authored shoulder weight/collision tuning remain future work.

## Play / verify

Use the pinned checkout and Blood compiler as described in README.

```sh
sh tools/court.sh check
sh tools/court.sh play
BONES_HEADLESS=1 BONES_DRAW=1 BONES_SHOT=/tmp/cloth.png sh tools/court.sh cloth
```

The cloth replay first fits the old mantle, replaces it with the live sheet, then walks/runs, changes direction and dodges. The physics regression uses the real imported Ash rig and tests pins, bounded motion and stretch, renderable mesh topology and reset behaviour across a discontinuous move.

![Native software Vulkan smoke capture](renders/live-mantle-smoke.png)

Standalone native qualification: the 150-frame replay completed without runtime errors and the 640×360 software Vulkan card-path rendered the enabled mantle. This is not an Apple Metal or WebGPU performance measurement.

![Back-facing live mantle during native walking smoke](renders/live-mantle-back-smoke.png)

A separate 800×450 back-facing walking capture confirms the live-model draw while moving. This is only a smoke check; inspect continuous folds and clipping in a real-time Mac replay.
