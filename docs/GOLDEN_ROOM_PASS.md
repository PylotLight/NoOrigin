# Golden-room production pass

Implementation of [the 17-domain quality audit](GAME_QUALITY_AUDIT.md), layered on the visual-foundation and NPC/cloth changes. The goal is one coherent, playable illustration-quality scene with reliable contact feedback before mass-producing levels. This is not certification that every Q0–Q5 roadmap item is finished.

## Delivered

- **Shrine:** seven original textured modules, a shared-design hand-authored 512-pixel atlas (albedo, tangent normals, packed metallic/roughness), 16,062 triangles / 4.02 MB. Old topology, room IDs and condition tags retained. Convex hulls separated explicitly so the pool/door are not silently blocked. See [Golden Shrine Art](GOLDEN_SHRINE_ART.md), source `tools/shrine_kit.py`, and validator.
- **Rendering:** independent indirect illumination through all cel bands, softer background ink, material-aware highlights/reflection. Element-specific committed cast and impact recipes (Cinder, Rime, Spore, Shadow), differentiated projectile light and finite residue. Keep old GI volume until a successful real rebake; static geometry and lighting still need native Mac/WebGPU comparison.
- **Motion and combat:** contact events on actual hits, directional small camera/haptic feedback, local 2–5 tick arm/weapon hold, bounded velocity lean and stagger direction. Authoritative input, action clocks, damage and collision continue; no global stop. Per-foot planted contacts from the existing Walker, no idle/dodge chatter. Rendered trail and mantle capsules use the presentation pose. See [Contact Feel](CONTACT_FEEL.md). Built-in reduced-motion, Camera shake and Flashes Controls are available in settings.
- **Original audio:** 86 runtime Vorbis clips (<1 MB total), two alternating variants for one-shot cues, two stereo exterior/crypt ambience beds. Import source is the [pinned Blood Sound palette](https://github.com/PylotLight/NoOrigin/tree/5db341d404a2e2ce19e023b8d53090913e91c66f/assets/audio/noorigin-sfx-v1); no new recordings or music. `tools/import_sound_palette.py` verifies source PCM hashes, generates assets + scene declarations; runtime hashes recorded in `audio/runtime/manifest.json`. Bone's scene loader names files and decodes them natively/web; mixer handles spatial cues and caps per variant. Ambient transitions crossfade, reduce level when the nearby goblin engages and use a scoped stone-room reverb; pause / loading stops the loop. Old cues remain fallback where no new mapping exists. A dialogue/music asset is intentionally not invented: add original or authorised final tracks separately on Music bus. The user already disliked the earlier procedural music samples.
- **Real surface interaction:** in narthex, successful Rime cast creates one collidable shallow ice platform over the authored wet-ground pool (no deep-water freeze). Successful subsequent burning cast removes it, slows the melted patch; per-room reset prevents stale body IDs. Draw and physics share the same shape/position. Existing authored room-wide reaction semantics are retained; no claim of precise projectile/area targeting, persistent world deltas, or freezing every pool.
- **Quality:** automatic/low/medium/high/ultra via Kit settings; added opt-in temporal AA for moving ink comparisons, F4 detail with sampled p95/p99 frame gaps and GPU p95 **when available** alongside current F3, quality tier and render scale. No custom hardware RT, fluid sim or vendor upscaler. Preserve the 60 Hz simulation.

## Run and verify

```sh
# Pin engine and compiler as in README. Run all scoped tests.
python3 tools/check_shrine_kit.py
sh tools/court.sh check
sh tools/court.sh play
sh tools/court.sh footwork
sh tools/court.sh gear
sh tools/court.sh cloth
# Native shrine replay. Five Returns through existing room order; wait for assets.
BONES_HEADLESS=1 KIT_MENU=play BONES_SIZE=1280x720 BONES_FRAMES=48 \
  BONES_SCRIPT="$PWD/tests/shrine.txt" BONES_SHOT=/tmp/shrine.png sh tools/court.sh play
sh tools/court.sh web
```

On-device compare native Metal and browser WebGPU at 120%, then 100% and 160%; use actual gameplay, not Blender stills. The F4 percentiles cover the recent half-second window, not a long-run benchmark; use warmed fixed-input replay and `BONES_TIMES=1` for separate GPU diagnostics. The cloud headless Vulkan software render is not a Mac/real GPU performance benchmark.

## Acceptance still outstanding

- Verified fresh native GI bake of the shrine and court, checking thin-wall leaks, direct torch/reflection agreement and rendered shader contrast. Software native baking was attempted but did not yield a validated new volume; previous `.bgi` is retained. On Mac: `sh tools/rebake_gi.sh court shrine`.
- Actual Mac Metal + WebGPU visual/latency capture, review TAA on moving cloth/ink, physical audio playback and sound mixing, water/ice transitions in a playthrough. Use built-in graphics quality settings, assess p95 16.7ms target on hardware; GPU pass budget not asserted from software rendering.
- Larger authored character lineup/face and hair polish, multi-layer clothing and powered ragdoll, full room/weapon cloth collision, dynamic GI and expensive atmosphere remain staged experiments rather than blanket defaults. Village kit & complete narrative/magic/crafting run require their own production iterations. No promise of jam-ready release from a scene smoke test.

## Final branch verification (2 January 2027)

- Final `tools/court.sh check`: **105 recipes parsed, 75 pure + 57 native game tests = 132 passed**. Earlier failed ice-world ray caught the need for `World.refresh()` immediately after adding/removing a body; final regression passes. The arrival-effect finite-lifetime, semantic surface mapping and shrine camera clamps are also tested.
- Pinned native executable built and final **54-frame settled shrine replay completed with exit 0** (`BONES_DRAW=0`, sim/load, not graphical proof). Court, narthex, combat cell, junction, root vault and shrine loaded; shade volume reported 2 cascades for shrine, 28/28 scene things built. The previous full software Vulkan capture completed too; it revealed the continuing arrival cyclone, framing and dark atlas defects, now corrected in the final sources. Compare [matched native sRGB captures](GOLDEN_SHRINE_ART.md); the final combined visually settled frame on a real GPU is still a gate.
- Final `tools/court.sh web` export succeeded with LLVM/LLD **23.1.9**, Blood 0.0.28; package is ~126 MiB raw. All 96 checked runtime assets (86 Oggs, seven GLBs, void model, arrival VFX and cel shader) are byte-identical to the final game assets. Physical browser execution is not certified: the local Chromium wrapper lacked its executable and the official headless browser download failed. Serve against a supported Mac browser for a real test.
- Genuine shrine GI bake attempt timed out while building the native scene baker. No new volume installed; use the native Mac rebake and compare, then commit validated results. Original 2-cascade file untouched.
