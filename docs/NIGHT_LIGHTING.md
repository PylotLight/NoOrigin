# Night-lighting and Cinder pass

## Root cause and treatment

The named Bones night looks were being overridden by positive scene sun heights. In Bones v0.11.0, `sky look=misty_night` installs the night weather, but `sun height=26` overrides the hour. `Kit.weather_for` obtains heavens from that signed height, and `sky/sky.blood` makes the moon the shadow-casting key below -6 degrees. The corrected scenes use negative sun angles, with the opposite solar bearing to preserve the intended key direction.

The court uses a cool slate palette, a narrower directional key and smaller amber pools. The courier's local lantern is kept warm but reduced to a 3.9-metre full-fuel range. The custom cel shader keeps three bands for solid objects, uses a darker occluded shadow floor, preserves actual sampled indirect lighting in every band, limits local-light and highlight energy, and uses the independent `tones=1` particle path for smoother fire/smoke compositing. No post-processed screenshot is used as a runtime asset.

Existing .bgi probes were generated under the previous scene setup. They remain real probes, but their gain is reduced to avoid an old broad bounce washing out the new key. Their colour is partially neutralised consistently in the shader rather than inventing a spatial lighting term. This is a transitional condition, not a validated new bake. On a supported GPU, run:

```sh
sh tools/rebake_gi.sh court shrine narthex combat_cell junction root_vault treasure_hollow cantor_sanctum
```

Validate that the new probes actually work on the same native and WebGPU views before raising scene `bounce` from the transitional gains. Keep the previous probes if the baker fails. The existing script verifies BGI size and magic before replacing anything.

## Cinder

The moving fire no longer draws a spinning emissive mesh. The Bones effect follows the shot: five flame tongues and two hot cores are attached with `ride 1` and long-life shot semantics, smaller flame fragments and sparks peel behind it, and rising smoke persists briefly. The projectile still has one gameplay-owned moving light; the impact adds a short torch-like flame bloom with its own short-lived contact light and smoke. No spell damage, timing, reagent cost or gameplay targeting changed. Continuous braziers use translucent smoke and core/flame cover rather than soft additive glow alone.

## Reproduction

The game is checked against pinned Bones v0.11.0 (commit 06a04713f02b0c316eb19b5cebb0fe0314963ed3) and Blood 0.0.28.

```sh
BONES_ENGINE=/path/to/pinned/bones sh tools/court.sh check
BONES_ENGINE=/path/to/pinned/bones sh tools/court.sh play
```

For a native 640x360 test replay, run the built game with `KIT_MENU=play BONES_HEADLESS=1 BONES_SIZE=640x360 BONES_SCRIPT=/absolute/path/to/tests/lighting_fire.txt BONES_FRAMES=60 BONES_SHOT=/absolute/path/to/flight.png`. Use 80 frames for the requested contact smoke frame. Timings and exposure/cel band readability require a real Mac GPU and WebGPU browser check as final acceptance; cloud software rendering is not a performance benchmark.

Sources: pinned Bones [sky weather and key](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/sky/sky.blood), [scene look overrides](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/kit/level.blood), [night angle and rendering](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/kit/kit.blood), [particle semantics](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/vfx/README.md), and [effect rendering](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/gfx/ink.blood).

![Actual native Cinder release frame](renders/cinder-night-court-smoke.png)

This is the integrated opening build, captured at 480×270 on the Linux software Vulkan card path at frame 60 of `tests/lighting_fire.txt`. The ASH release has spent its reagent and the new dynamic warm light is visible against the cool court. It is an actual game frame rather than a composited mockup, but is not a full flight/impact visual review or a Mac frame-rate measurement.
