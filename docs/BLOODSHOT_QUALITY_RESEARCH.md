# Bloodshot — how to achieve stronger production visuals
**Research checkpoint: 2 January 2027 (AEDT).** Companion to [visual-quality roadmap](VISUAL_QUALITY_ROADMAP.md)
and the [actual No Origin studies](../assets/visual-dev/bloodshot-v1/README.md). Online primary sources are linked
inline; the exact v0.1.2 documentation was also checked against the local tagged source. Community
examples were reviewed as research, not downloaded for reuse, and their render claims are authors'
reported results rather than tests on Lochy's Mac.

## The main discovery

Bloodshot is capable of the physical light, detailed assets, atmosphere and cinematic composition
we saw in online examples. But the renderer is not an art-generation model. The initial seven
study frames use real geometry, with 96–112 spp and five denoise passes; the most obvious remaining
quality defects are **coarse silhouettes, boxy human anatomy, flat faceted normals, repetition,
under-developed textures and the absence of an authored anime lighting treatment**. Doubling
sample count can reduce variance; it cannot produce folds, facial features, high-resolution painted
material detail, or good silhouettes. A smaller well-designed scene is a better next target than
a larger low-poly procedural village.

The new evidence also shows a more scalable approach: use the highly authored GLB and material
pipeline for hero assets, separate Bloodshot for native cinematic capture/finishing, and use Bones'
actual cel style for playing the game. Do not mandate that every hero mesh be described as code
just to use Bloodshot. Our current village generator was written in Python/Blender for asset
authoring only; gameplay stays in Blood.

## What the good upstream and community examples do differently

| Reference | What to inspect and borrow as a technique | Relevance and limitations |
|---|---|---|
| [Celadon source (v0.1.2)](https://github.com/anomalyco/bloodshot/blob/v0.1.2/src/examples/flagship/celadon.blood) and [first-film tutorial](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/first-film.md) | Curved ceramic profile with carefully shaped rim, recessed foot, controlled PBR glaze, designed soft key/rim, narrow focus and adjustable shot parameters. | Best first calibration run for MetalRT. The same asset under two key positions reveals whether its surface is physically responding. |
| [Glass & Gold / full source](https://github.com/iamdega/bloodshot-vs-blender/blob/main/bloodshot/s5_jewel.blood) and [benchmark](https://github.com/iamdega/bloodshot-vs-blender) | Purposeful jewel facets and gold silhouettes, reflected studio panels, dispersion and depth of field. Twin implementation in Blender offers a useful control. | Technique donor under MIT, built on older Bloodshot commit `a2abdbf479cffd4a6163338211357da1a411628d`. Author reports 8m07 vs 2m21 for Glass & Gold on RTX 5070 Ti Windows, 1080p30 90 frames; one trial, compile costs excluded, no Windows OIDN. Not proof of Mac speed or anime quality. |
| [Mokum trailer](https://github.com/jackdnl/mokum-trailer), [production asset inventory](https://github.com/jackdnl/mokum-trailer/blob/source/ASSETS.md) | Carefully assembled real-world geometry, separate takes, tightly designed camera movement, VFX and glass passes, shot-specific lighting and finishing. Asset manifests associate scene files with hashes. | Strong evidence of what a fully authored world can look like. One high-detail impact proof expands to ~1.5 GB; complete production is ~50 GB. Pinned older renderer with production patches. Custom MITNC license and per-asset credits: **research only**, do not pull the asset pack or soundtrack into the jam game. |
| [BloodshotWalk](https://github.com/rkumar-bengaluru/BloodshotWalk) | Parameterized object/material and simulation setups (`photo_break`, `number_jars`); reproducible build and adjustable glaze/light angles. | Apache-2.0 repo, author-tested v0.1.1 on M5. Their minute-scale reports at 1080p30 are different scene workloads, not comparable to our CPU renders. Good original code-structure reference for reusable props and breakable objects. |
| [BloodGrip](https://github.com/IchoTolotos/bloodgrip) | Movement with deliberate mass, part-specific rig behavior, lens/focus selection and camera take checks. Full [first-shot source](https://github.com/IchoTolotos/bloodgrip/blob/main/examples/first_shot.blood). | MIT, tested on `aeab5ed` with Blood .23. Evaluate separately; adapt framing principles for threshold approach, ward reveal, and deeper cavern rather than introduce handheld camera into normal gameplay. |
| [BloodBank catalog](https://github.com/rbalage/bloodbank) / [maintainer's upstream community catalog proposal](https://github.com/anomalyco/bloodshot/issues/321) | Discovery of films, guides, parameter presets and preview stills. | Useful for scouting technique examples and reading source, not a license registry. Verify each item's own license, attribution, version and jam rules before including code or assets. |
| [Upstream performance issue #801](https://github.com/anomalyco/bloodshot/issues/801) | Author reports divergent results with automatically selected light sampling, glass lighting and guide filtering across versions. | Treat reported differences as hypotheses, not bugs already proven locally. Strong reason to save matched crops, backend, SPP, version, sample seed, and per-frame costs. |

The benchmark and production film demonstrate that high fidelity can demand stronger asset
creation and more renderer work. They do not show a magic high-quality flag. For No Origin,
choose one hero, one relic, a five-piece dungeon kit and a single beautiful composition, then
scale the approved visual language. No third-party example meshes, textures, footage, recordings
or code are included in this branch.

## Pinned renderer and hardware matters

- Stable tested in our actual scenes: [Bloodshot v0.1.2](https://github.com/anomalyco/bloodshot/releases/tag/v0.1.2),
  commit `51d990d40acee1a1f05b49c5e3b9806cad23548a`, its pinned Blood 0.0.23.
- The current upstream [dev README](https://github.com/anomalyco/bloodshot/tree/dev) describes Blood 0.0.29
  and experimental improvements; do not point the archived source at dev and assume API compatibility.
- The branch preserves the exact 0.1.2 output. Test any future upgrade in a separate clone with both an
  existing film and new film, and compare rendered crops and frame timing.
- Our worker ran the Linux CPU tracer with a software Vulkan host. Hardware MetalRT on Apple Silicon
  has features and throughput the worker could not exercise. The v0.1.2 release documents richer
  lighting/atmosphere, denoising, 16-bit output and several renderer improvements; test actual support
  in the intended Mac backend rather than assume all backends have identical implementations.

## Mac quality calibration: do before building another scene

Run the [pinned setup](https://github.com/anomalyco/bloodshot/blob/v0.1.2/docs/setup.md) in a fresh directory.
The first test isolates the renderer from our meshes. No Origin's surface and dungeon commands
are in their own READMEs. These are the official documented CLI patterns adapted to our shots;
MetalRT and OIDN success on the user's Mac is an outstanding gate, not an established test result.

```sh
git clone --depth 1 --branch v0.1.2 https://github.com/anomalyco/bloodshot.git bloodshot-v012
cd bloodshot-v012
./scripts/bloodshot setup
./scripts/bloodshot build celadon
BLOODSHOT_GPU_INFO=1 BLOODSHOT_SPP=16 ./target/celadon --size 640x360 --scale 1 --stills target/cal-16 --at f57 --json
BLOODSHOT_GPU_INFO=1 BLOODSHOT_SPP=64 ./target/celadon --size 640x360 --scale 1 --stills target/cal-64 --at f57 --json
BLOODSHOT_GPU_INFO=1 BLOODSHOT_SPP=192 ./target/celadon --size 640x360 --scale 1 --stills target/cal-192 --at f57 --json
BLOODSHOT_SPP=64 BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_QUALITY=high BLOODSHOT_DENOISE_AUX=prefilter \
  ./target/celadon --size 640x360 --scale 1 --stills target/cal-oidn --at f57 --json
BLOODSHOT_AOV_DIR=target/cal-passes BLOODSHOT_SPP=64 ./target/celadon --size 640x360 --scale 1 --still target/cal-beauty.png --at f57
./scripts/measure aov-sheet target/cal-passes auto target/cal-passes.png --json
```

OIDN (Open Image Denoise) is a **Mac MetalRT option** in this pinned release; the literal setting
errors on Linux/Windows instead of silently replacing the built-in spatial filtering. It supersedes
the spatial filter instead of adding a second filtering pass. See the
[tagged rendering guide](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/rendering.md).
Choose low-resolution test plates first and compare detail crops at 1:1; test all frames at native
target size before judging short hair or tiny ornaments. Don't assume quality from a screenshot
resized into chat.

### Diagnosis matrix

| Symptom | Keep fixed / change one item | Practical action |
|---|---|---|
| Random grain in shadows | Same frame, seed, material and lights; 16 vs 64 vs 192 spp | Increase SPP only if the error is Monte Carlo variance. Check bounce count if indirect fill is missing. |
| Hot isolated dots on metal/glass | Remove one bright light, compare `filter_glossy` 0 vs 1 | Check watertight shell orientation, IOR, overlapped surfaces, `firefly_limit`, sample distribution. Regularization biases shiny reflections, so compare a close crop. |
| Flat face/blocky limbs despite clean image | Render with plain gray material, same camera and key | Sculpt/retopologize and improve smooth/custom split normals first. Increase complexity only near projected silhouettes; use crease normals on hard edges. |
| Stone, cloth or wood looks plastic | Compare unlit albedo, normal/roughness/AO guides and flat gray diagnostic | Separate albedo color (no baked directional shadow), normal relief and roughness data. Use filtered maps, intentional wear and color variation. |
| Glowing windows swallow outlines | Render with exposure fixed; reduce emission and increase motivated practical light | Distinguish luminous window surface from the actual lamp; don't make all material pure emissive. Preserve energy and shape with visible frame silhouette. |
| Background hides hero | Switch to a neutral clay material and inspect thumbnail/grayscale | Fix foreground/background value separation, focal contrast, layered planes and light placement. Use height fog to separate distance, not wash everything white. |
| Shadow flicker emerges in movement | Compare three neighboring source PNGs with no temporal history, then test temporal smoothing | Avoid early stopping and excessively high denoise when moving detail smears. Reset history at cuts; use higher samples only where needed. |
| Thin eaves, hair, twigs look jagged | MetalRT `--trace-detail 2` at small crop; compare equal primary sample budget | Trace twice per axis; four sample sites share budget. Check actual GPU memory and don’t assume 2x increases shading detail. |

Source: [rendering and diagnostic controls](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/rendering.md);
[material maps and OpenPBR](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/materials.md);
[geometry, smooth normals and bevels](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/geometry.md);
[directed light and atmosphere](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/lighting.md).

## Render and material recipe for the next No Origin study

1. **Hero sculpt and source mesh**, not primitive mannequin. Author one turntable-ready head and hair
   silhouette, layered cloak/trousers, boot seams, straps and rigged hands. Face proportions and
   silhouette are approved against the original concept in front / three-quarter / side before any
   cinematic lighting. Use Blender to sculpt or custom geometry in Blood if it produces the same quality.
   Export original master geometry as GLB with baked 2D UV images; keep a source file for editing.
2. **Asset material board.** Include character skin, wool/leather, timber, chipped stone, slate,
   bronze and crystal. A single diffuse-colored procedural texture is not enough. GLB supports
   albedo, normal, metallic/roughness, ao and emissive maps in the [pinned importer](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/geometry.md).
   Start with shared tile textures for modular ruins and authored UV atlas for the hero. Keep
   base color and emissions sRGB where appropriate, scalar roughness/metalness/ao and normal
   data linear. Treat glTF's G/B metallic-roughness channel packing correctly; avoid color-space
   multiplication mistakes. Do not use baked studio highlights as albedo.
3. **Deliberate geometric detail.** Bevel light-bearing large edges, use curved profile silhouettes
   with projected edge tolerance, use smooth normals across organic shapes and split hard
   material edges. Smaller relief can be encoded in normal maps; silhouettes must be geometry.
   Bloodshot v0.1.2 has `Mesh3D.creased_normals`, bevel/extrude, subdivision, decimation and
   displacement helpers for code-built pieces. For environment masonry where UV seams are
   awkward, test `Material3D.triplanar_scale`, tiling in world units, with stone surface maps.
4. **Light the hero, then set.** Start neutral, one directional or soft key, grounded foot shadow,
   cool secondary/back light only where the outline disappears. Lantern amber is then a local
   practical, not global scene fill. Use analytic height fog, separated foreground props and
   dark midground. Add short-lived magic particles, fine sparks/edge light and a focused beam only
   after silhouette/readability passes. Keep physical PBR on offline cinematics as one look option,
   but run a true cel control in Bones for gameplay before asserting they match.
5. **Quality presets.** Draft 480×270 12–16 spp; review 768×432 64–112 spp; hero still 1280×720
   at 128–256 spp *only after* choosing the approved asset/shot. Test OIDN / native filters at the
   same budget. Reserve expensive caustics/volume effects for hero cinematics, keep runtime VFX
   cheap. `BLOODSHOT_ADAPTIVE_ERROR=0` is useful as a fixed control; test tolerance separately.
   On many unequally lit lanterns, compare `BLOODSHOT_LIGHT_TREE=0` vs `1` at identical seed, SPP
   and light placement; don't automatically force it in all scenes. `BLOODSHOT_BOUNCES` controls
   ray depth independently of samples; insufficient depth can blacken glass and lose indirect fill.
6. **Parameterize / prove / export.** Add actual typed `FilmParams` controls (key power/width,
   focal length, exposure, fog amount, roughness, shadow palette) so future films can change
   values with `--set` without rebuilding. Existing study films do not expose these parameters;
   this is a proposed next code task. Use lint/verify, selected native stills, 1 fps storyboard,
   short moving sample at final cadence, then only after approval final export. Record elapsed
   timings, exact source/environment, dimensions, seed, SPP and appearance. Rendered shots never
   substitute for actual uninterrupted gameplay in the jam trailer.

### First acceptance experiment (one room, no feature expansion)

- Same locked camera, focal target and placement: **current procedural hero**, **higher quality authored GLB**
  and **actual Bones cel treatment**. Compare character height at gameplay camera and closer portrait,
  gray material turntable, lit matte surface and rich material. No additional content mandatory.
- Same two world camera positions as the current surface board: replace only the background foliage and
  modular facade material; compare dawn and blue hour without altering geometry and camera in the same A/B.
- Four material swatches and one rune/VFX with matched seeds, two warm/cool lighting setups, then a
  three-second motion sample. Report shape and readability separate from software noise.
- Retain raw frames, measured time/memory/renderer (not predicted Mac speeds), source GLB/asset manifests,
  and direct source references. Only ship assets after the [visual quality and runtime gates](VISUAL_QUALITY_ROADMAP.md)
  are met. If the renderer can match Celadon but our hero remains blocky, time goes to asset design,
  not another renderer or 4K export.

