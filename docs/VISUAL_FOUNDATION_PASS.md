# Visual foundation pass — No Origin

This branch implements the first visual-quality pass against the original village and flooded-crypt concept boards, grounded in the existing Bones v0.11.0 and Blood 0.0.28 game. It does not replace the engine or rewrite the content/survival systems. Baseline: content/buildout at 3855af090e52586c4e9ecbddb03e507184e17e2d. Native Metal and browser WebGPU visual sign-off is still required.

## Why this pass

The current reference gap is not primarily triangle count or unavailable rendering technology. The existing cel shader was omitting style-controlled bloom, AO and free particle motion. Court beacons were solid primitive fire shapes, with non-shadowed lights. Large identical blocks, random moss spheres and unresolved water placeholders dominated the scene. Animation was starting to support separate aim/travel and two-hand swords/staff, but needed grounded poses, motion at the attachments and coherent hit feedback.

Priority: one attractive, legible playable room, with the hero, normal action, light/water and magic in the same scene, before expanding the world.

## Architecture decisions

- Retain authoritative 60 Hz Blood simulation and Bones camera/geometry. The existing gameplay state/timing and save dimensions must not derive from render effects.
- Prefer current pinned engine functionality over custom systems: [style settings](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/style/game.blood), [Ink.over](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/gfx/ink.blood), [VFX](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/vfx/README.md), [animation](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/anim/README.md), [GI](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/gi/README.md).
- Baked probe GI is the default for native and WebGPU. The custom cel shader uses sky/probe reflection for a restrained sheen, not a native-only hardware ray tracer. Do not interpret static probes as moving indirect light. Dynamic low/medium probes can be an optional measured experiment after art and performance sign-off.
- The game retains one distinct warm/cool palette, with ambient surface texture quieter than playable silhouettes. Strong highlights, thin ground lines, soft distant fog and distinct elemental cues. PBR is selectively art-directed; don't turn every surface metallic.
- Original asset sources belong in the game/source tooling and lightweight deterministic recipes. Use Baku/Blender for precise prop and character authoring, standard self-contained GLB plus compatible maps and named parts. Retarget and validate imported motion, don't discard the functioning Ash controller. Reference: [Bones glTF](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/gltf/README.md), [Baku guide](https://github.com/anomalyco/baku/tree/v0.7.5), [Arc System Works technical-art talk](https://media.gdcvault.com/gdc2015/presentations/Motomura_Junya_GuiltyGearXrd.pdf).

## Landed, and measured

- Explicit cel `glow`, `creases`, relief and 60 Hz effect pulse; roughness/Fresnel-limited reflection in the material and water looks. One point source per court brazier, two focal shadows, layered continuous fire/smoke/embers, active-room ownership and a dark lantern pane when the charge is zero.
- Generated original irregular paving, actual shallow water in the shrine/narthex/Cantor side pools, carved ruins and clustered foliage. See [ART_FOUNDATION_PASS.md](ART_FOUNDATION_PASS.md) and its reproducible recipe generator. Original paving: 655 parts / 48,584 triangles. New: 464 parts / 18,904 triangles, approximately 61% fewer. The following equal-camera CPU model-demo images are actual isolated model previews, not game screenshots:
  - [Before paving](renders/visual-foundation-paving-before.png)
  - [After paving](renders/visual-foundation-paving-after.png)
- The existing Ash asset was regenerated from its original Blender source with 29 joints instead of 21 (eight independent scarf-chain bones), retaining the same 14,308 triangles and both outfit variants. Actual importer validation checks both named spring chains. Belt lantern swing and directional recoil are deterministic; staff / greatsword transform agrees between simulation and rendering, and surface-localized impact effects preserve authoritative damage/timing.
- Extended gear replay for shortsword and greatsword, regression tests for real paired grips, lantern behavior, scene prefab expansion, flame parse, geometry and pool depth. No new external art, external material or copyrighted music added.
- Verified on the Linux cloud using Blood 0.0.28, Bones v0.11.0, Clang 19: **75/75 pure tests + 39/39 native game tests = 114/114; 95 recipes read; typecheck passed**. Generated paving `--check` passed, rebake helper shell syntax, dry-run, unknown and duplicate argument checks passed. The two older movement assertions assumed pre-refactor one-handed staff poses; they were replaced with actual paired-weapon timing, spacing, motion and recovery checks, not disabled. These tests do not prove the physical GPU/render quality.
- Linux software Vulkan (Mesa lavapipe, full shader path) built the native game and rendered 20 headless frames at 640×360 with Ash and mantle loaded, all 61 court things built and the old 3-cascade court probe loaded. The [actual game smoke screenshot](renders/visual-foundation-court-smoke.png) is low resolution and uses the old bake; not a Metal/WebGPU benchmark or a finished art target. The initial smoke identified excessively opaque flame tongues; the final recipe uses additive core and lighter coverage, with particle shadows disabled while the physical lamp retains its scene shadow. The second 20-frame capture exited successfully.

## Run and qualify

Use the documented pinned Mac checkout in README. First check and compare same camera and resolution to the original builds.

```sh
sh tools/court.sh check
BONES_TIMES=1 BONES_HEADLESS=1 sh tools/court.sh replay
sh tools/court.sh footwork
sh tools/court.sh gear
sh tools/court.sh web
```

For real captures do **not** set DRAW=0 or HEADLESS unless explicitly measuring the headless build; run native replays and the separately exported browser with WebGPU. Record baseline and current images / clips from the same replay. Use native pass timing as a diagnostic, not a normal-frame rate claim; F3 counts frame delivery, including vsync, and is not GPU timing. Target ~60fps on supported primary Mac at 720p and 1080p with p95 close to 16.7ms; keep the simulation independent from rendering.

The old `.bgi` files are preserved so there is no fabricated or silently generated probe data. Geometry and static light changes invalidate those visual bakes. **Rebake on supported GPU before merging this change as a finished visual pass.** The helper stages every selected room and refuses to install output if any bake fails:

```sh
sh tools/rebake_gi.sh --dry-run
sh tools/rebake_gi.sh court shrine
sh tools/rebake_gi.sh                  # all rooms; 102 MiB raw probe volume set
```

It preserves the previous cascade counts (court 3, crypt 2) and per-room spacing (0.75m/0.70m), and centers around 0,1.5,0 or 0,1.4,0. The actual baking path is the pinned Bones scene baker; no generated GI bytes are asserted in this PR. Verify the new bounds and shading, especially around thin walls, doorways and water. Record the new hashes, check the browser package size and commit the valid rebakes on the PR branch. Existing stage/cast data is preserved.

## Visual review checklist

- [ ] Same camera 120%, baseline and before/after court under night light; test 100% and 160%. The ground reads as irregular stone, not dozens of equally prominent black seams.
- [ ] One torch emits animated tongues/core, sparks and light that responds to occlusion. No duplicate lights, smoke or old-level emitter after transitions.
- [ ] Player lantern light/visible pane follow fuel and the same belt/socket transform; burn-out visible, refuel restored.
- [ ] Verify roughness response on metal, matte cloth and stone; no black crush or blown-out highlights, no frozen 8fps fire. Confirm material on actual model rather than a standalone recipe compiling.
- [ ] Play flooded/shrine area: grounded scene depth, water edges, cool/amber contrast; no invisible obstruction or fake frozen-ground gameplay.
- [ ] Walk/run all directions, move and aim independently, sprint stop, rollback, costume change, 2-hand staff/greatsword and short blade. Both wrists agree on weapon grip; foot lock and silhouette readable.
- [ ] One combat encounter with impact located at contact, directional recoil and appropriate SFX/particles. No multiple-hit regression, event ordering drift or camera obstruction.
- [ ] Native Metal and **actual** browser build (not legacy Canvas2D) tested at game camera. Warm replay, p50/p95/p99, native GPU pass budget, WebGPU feature parity and memory/ZIP budget recorded.

## Next gates (not implied by a compiler pass)

The gold-standard asset pipeline still needs artist-authored UV/albedo/ORM/normal atlases, hand-directed face/hair silhouettes and more pose polish. Fine cloth drape and larger powered ragdoll effects, directional contact against continuous swept weapon geometry/target capsule where useful, robust state-driven environmental freezing and real dynamic probe GI are separate measured changes if not implemented by this pass. Do not bulk-generate more content or globally increase samples until these on-device comparisons show that the quality upgrade is perceptible at play distance.
