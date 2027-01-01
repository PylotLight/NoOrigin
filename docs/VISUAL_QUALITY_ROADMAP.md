# No Origin — visual quality and asset production roadmap

**Date:** 2 January 2027 AEDT. **Status:** Agent-ready design, not implementation. Companion to `docs/ROADMAP.md` (production gameplay).  
**Baseline:** PylotLight/NoOrigin main `2a1d1fb4233f47506f553e7f12269c46a93e61bd`. Legacy Blood 0.0.30 WASM + Canvas2D world, actual WebGPU presentation/grade; not yet Bones real-time world geometry. Keep main playable.  
**Production engine candidate:** Bones v0.11.0 `06a04713f02b0c316eb19b5cebb0fe0314963ed3` using Blood 0.0.28.  
**Offline film:** Bloodshot v0.1.2 `51d990d40acee1a1f05b49c5e3b9806cad23548a`, its pinned Blood 0.0.23. Separate compiler environments. Never conflate film and gameplay performance.

## 1. Decision and evidence

Visual priority is **one excellent textured and rigged protagonist, one modular environment kit, the actual live Bones cel look, and one readable action scene**. Do not keep raising path-tracing samples on primitive placeholder geometry, or spend engineering time on a new graphics engine. Target illustrated dark fantasy: clear character silhouette, well-observed costume folds and expressive face, selective rich detailing, warm amber sanctuary vs cool cyan crypt, restrained ruby magic. Not photoreal with an outline filter; not an untextured polygon model with flat lighting.

**Pivotal source finding:** the exact pinned Bones already documents a live whole-game `cel` style across 2D/3D/native/WebGPU/WebGL2. It supplies two hard tones, depth/normal lines, hair light band, styled VFX, and programmable `.style`/WGSL hooks. Start there, not a replacement renderer. The separate `engine/model/INK_IN_GAMES.md` explicitly labels a proposal unbuilt; do not confuse it with the implemented style API. No Origin itself still needs qualification.

All seven shots were genuinely rendered by native Bloodshot 3D, Linux CPU tracer on a host with software Vulkan (llvmpipe/lavapipe). This is not gameplay footage or a benchmark of real Metal/WebGPU hardware.

| Shot | What worked | What to improve |
|---|---|---|
| 01 Refuge | Settlement layout, trees, pathways | Mountain/canopy faceting; asymmetric foliage and painted texture |
| 02 Crossing | Bridge leads to cyan ward; tactile warm windows | Preserve this readable goal composition in gameplay |
| 03 The ward | Layered gate ornament and textured architecture | Break the scene into reusable props/materials, not one whole scene mesh |
| 04 Blue hour | Same camera, cooler fill and warm practicals | Fix exposure while comparing; preserve readable dark materials |
| 05 The descent | Traveler, layered hallway, glowing gate | Bricks/floor too uniform: chipped edges, stains, alcoves, variation |
| 06 Lantern bearer | White hair/red scarf/lantern identity and depth | Angular pose, sleeves/coat tails; proper anatomy, skinning, texture |
| 07 The pilgrim | Visible eyes/brows/nose/mouth, lantern, scarf | Polygon mannequin remains; do not merely increase mesh counts/spp. Sculpt face, eye shapes, hair clumps, clothing |

Measured offline receipts: original village GLB ~35.36 MB, Bloodshot scene 73 mesh groups, 918,776 verts/344,074 tris, four 768×432 stills ~218.75 s while sharing CPU; dungeon 15 mesh groups, 155,450 verts/208,336 tris, three 768×432 stills 96 spp/5 denoise passes, ~101.63 s while sharing CPU. Board records 96–112 spp/5 denoise. Earlier Ember Reliquary actual metallic/ruby refraction study 640×360 96 spp/5 denoise; 384×216 12 fps 3 s CPU orbit at 24 spp took ~20.4 s (36 frames), showing lower-sample temporal specular sparkle. The seven shots are **stills assembled into an animatic**, not skinned animation or proof of runtime fps. Current assets are cinematic previsualization, not ready-to-ship anime models.

## 2. Asset contract / source-of-truth

```text
Original concept sheet + style palette + provenance
 -> editable mesh/sculpt/model recipe + UV/paint + rig/clips
    -> production GLB, LODs, atlas, collision proxy + sockets -> Bones asset / anim / style / VFX
    -> offline master or explicitly posed GLBs -> Bloodshot cinematic cameras, lights, grade
    -> optional sprites/icons/portraits/VFX PNG atlas + frame metadata
 -> validation receipts / quality comparison / size and budget reports
```

One semantic asset ID, master source and provenance per asset. Proposed structure (adapt to actual production game's asset root): `art/briefs/` palettes, refs, proportions, camera; `art/source/{characters,environment,props,effects}/` editable masters/recipes/paint; `production/assets/{characters,environment,props,materials,styles,effects}/` generated runtime GLBs/atlases and manifest; `art/cinematics/` pinned offline film sources, shot manifest and selected outputs; `art/validation/` camera sheets, logs, model costs. Large temporary renders, EXR caches, compiler/pkg stores stay outside browser package. Commit only approved selected previews and reproducible small sources; large original masters kept separately as necessary with checksums.

Per-asset manifest: id/version, source, output SHA256/size, axis/up/forward, metres/ground pivot, bounding box and independent collision/nav proxy, named material slots/maps, LOD counts, joints/weights/clip names and events, socket transforms (`hand_l_lantern`, `hand_r_cast`, `back`, `head_look`, `feet`), runtime/cinematic variants, loader/fallback compatibility, author/license/provenance and source/output hashes. Record generation date, original prompt or deterministic recipe, tool/model/version, edits, donor obligations. Ensure jam rules allow included material; no protected works or unlicensed examples, pre-jam assets without organizer clearance, or unrelated existing lore.

World units metres, +Y up, gameplay forward -Z (Bones docs). GLB file export may use +Z; pinned `gltf.turn` explicitly distinguishes recipes vs files. Verify witness 1m cube, forward arrow, floor y=0, foot pivot and lantern attachment before importing every kit. Avoid double rotation. Hero suggested 1.75m (our ~3 scene-unit film character is not runtime scale), door ~2.3–2.8m clear height and ~1.2–1.6m clear width, 1m modular grid.

## 3. Make one protagonist excellent

### Reference first

Approve original front/rear/side/three-quarter neutral sheet and same-proportion expression/pose sheet: neutral/resolved, surprised, tired/hurt. Defined eye line, chin, silhouette, hand scale, hairline/ears. White swept hair with intentional clumps, charcoal travel coat, narrow wine-red scarf, utility strap/satchel/leather gloves, brass lantern. Distinct colors: dark charcoal base, cool blue-violet shadow (not black), off-white hair with coherent band, subdued red and bright cloth edge, bronze/amber light. Select at actual play-camera height (test 40, 80, 140 px as well as portrait). Don't turn the concept into existing copyrighted character art.

### Route selection — A/B/C proof, not speculative tooling

1. **Original rigged/painted GLB**, authored with conventional sculpt/retopology/UV/rig tools (e.g. Blender) or procedural-assisted; main contender for close-ups. Runtime stays Blood-native even if art tools aren't Blood. No value in writing our own DCC.
2. **Bones sculpt/cast donor:** pinned `sculpt.read`, `Recipe.make(How {map:2048, most:20000})`, `look`/quality reports and export. SDF meshes, anatomy, draped cloth, fingered hands, hair locks, gear binding and face shapes. `tools/bones sculpt guide`, `look`, `export`; docs detail `look FILE --face all` and `export --shapes` for relevant heads. Source `library/sculpts/traveller.txt` is structural API reference, not final art. Docs warn near temples and faces still limited. Create prototype with our own costume; validate skin/clip/face before deciding. Bones `anim.HumanDesc` is useful rig/body seed not automatically anime.
3. **Painted directional standee fallback** original high-res art with fixed bounds/feet pivot and shadow. Legacy atlas is actually 512², 128px cells, pivot (64,112), S/W/E/N, idle 0, walk 1,2,3,2 @8fps; lacks other needed moves/directions. Production 6–8 frame walk, cast/attack/hit/dodge/idle, eight dirs if required, clean alpha across bright/dark, stable pivots and depth/contact shadow in 3D scene. Don't use low-res atlas as close-up portrait.

Optional Bloodrig [v0.11.0](https://github.com/Eliasdevai/bloodrig/releases/tag/v0.11.0) deterministic JSON rig/GLB and offline sprite bake, [output exception](https://github.com/Eliasdevai/bloodrig/blob/main/LICENSE-EXCEPTION) to AGPL allows output use subject to its terms, runtime/CLI/WASM remain AGPL; verify output/rig import and don't bundle donor runtime by accident. Platelet [v0.3.2](https://github.com/corasan/platelet/releases/tag/v0.3.2) MIT procedural 2D props/atlas candidate, use selectively for icons/fallback; don't mix pixel packs with painted cel hero. Both source-verified in prior research, not measured in No Origin. Compare same brief, direction/pose/camera, facial/cloth fidelity, silhouette, GLB/atlas bytes, rig deformation, browser import time. Choose simplest meeting quality bar.

### Mesh and materials

- Topology loops around eyelids/mouth/jaw/neck, elbows/knees/hips/wrists/shoulders; sensible A/T rest pose. Smooth normals over anatomical curves, deliberate hard edges on armor. No tube/box limb approximation in accepted hero, disconnected neck, coplanar faces, inverted normals or overlapping scarf/collar. Real fingers where visible, proper thumb/back grip, believable hands holding lantern.
- Hair: authored stylized large clumps then secondary locks, 2–3 clear tone bands; preserve fringe, rim, facial eye visibility. Avoid hundreds of noisy flyaways, blended hair sorting. Coat panels/folds/seams, thickness, hem, controlled secondary motion via bones; separate equipment slots. Geometry for edges and silhouette, normal/paint for stitching. Mark root/pivots/sockets and equipment hiding geometry.
- Suggested runtime budgets (**starting targets**, not measured engine limits): protagonist 12–25k tris, 24–48 joints (≤64 initially), ≤4 normalized influences per vertex; LOD1 40%, LOD2 15–20%; 1–3 materials, 4–12k NPCs/foes, close boss 15–25k only if profiled. Cinematic master may be more detailed. Preserve hands/face/hair/lantern and cloth silhouette when decimating. Bones glTF retains strongest 4 weights from source; explicitly export ≤4. `gltf.write_lods/read_lods` documents MSFT_lod; verify actual runtime switching and clips rather than assuming.
- Source texture 2048² editable, 1024² initial runtime hero atlas, reserve face/hands, consistent texel density and 8–16px mip gutters at master. BaseColor sRGB painted macro forms/seams/hair bands, no double baked directional shadows. Normal tangent-space (verify green/Y and basis), controlled fine folds and engraved marks; ORM linear AO=R, roughness=G, metallic=B; metal only fittings, skin/cloth/hair dielectric. Emissive narrow rune/lamp, not all surfaces bright. Opaque/mask prefer; alpha blend only when needed. Use compressed BC/ASTC/KTX2 where checked on actual caps, PNG fallback (Bones docs). Normal/data never JPEG color compression; mips vector-normalized; no unique 4k textures for repeated props.
- Asset acceptance: GLB round-trip, geometry check, no clipping, pose skin and attach sockets on all LODs, turntable and four faces. Representative PNG showing diffuse normal/roughness swatches. Weight and triangle budgets reported. Independent visual and collision mesh.

### Animation integration

Author one set of idle (breath/blink), walk/run/stop/turn, dodge, light hit, cast windup/release/recovery, hit react, pickup and death, face expression for portrait. Real-time gameplay fixed tick; visual pose may hold stylistic 12–24fps if feet/events stay correct. Usually in-place character driven by sim, measured walk speed compatible with clip foot contact. `anim.Rig`, `Anim.from_clip` or `anim.Own`, blend/machine/IK and `Rig.palette` + `gfx.Batch.push_skinned` documented. Validate root/pose transforms and skinning. Event markers map to authoritative Blood attack timelines; no damage based on animation frame count. Test player arm raised, lantern grip, stairs, 180-degree turn, evade, cloth clipping and hand/face expressions. One hero and one satisfying fight before producing dozens of characters.


## 4. Modular world kit: one room before procgen

The film village GLB and procedural corridor are visual studies. Split into named modular assets and semantic props, reusable for authored/game-generated rooms and cinema. Keep mesh complexity in silhouette, cheap normal/paint for millimetre details. Avoid geometry for every brick and cobble individually in shipping build.

**Foundation:** 1m grid, 2m/4m wall segments, floor panels, corners; actual clearance for 1.75m hero, 1.2–1.6m doorway, stair rise/run consistent with collision/ground. Every module includes snap anchors/orientation, ground pivot, collision/nav proxy, LODs, material IDs, deterministic decor seed and interactables ID; test wall/roof occlusion, shadows, stairs and door sweeps. Separate physics/nav from decorative geometry. Runtime collision ignores tiny rubble while props don't block path, spawn, combat zone or exit.

**Village mini-kit:** timber/plaster wall, warm window practical, door/opening, tiled roof and gable/beam, bridge board/railing, cobbles, stone boundary, shrine/ward, workshop sign, lantern/barrel/crate, 3 tree silhouettes, foliage cards, four rock/clutter variants. One lived-in building vs one neglected repaired facade/moss; silhouette variety vs identical faceted mountains/canopies. Shared wood, plaster, roof, stone, metal textures; strong path to sanctuary. Decorative leaves/flowers near edges, no combat clutter on paths.

**Crypt mini-kit:** 2m masonry panels (4 visible variants), inside/outside corner, broken edge, arch/voussoir variants, pillars, stair/landing/floor, altar/ward gate, relief/niche/tomb, rubble/moss/root/damp overlays. Vary broad stone value and chipped edges, recesses, old asymmetry. Selective damp stains/grime in joins and floor; avoid perfectly uniform brick wall seen in shot 05 and noisy texture everywhere. Use larger forms and trim at entrances/goal; keep hazard/floor readability.

**Materials:** 5–7 shared masters per biome. Editable painted macros and tileable original texture sets, consistent world texel density (working 256–512 texels/m), trims/UV seams and selective geometry; normal map engravings, cloth, timber and stone. Albedo variation and edge wear mild; roughness, normal and AO differentiated (wood vs slate vs metal). Use pinned Bones `mat.Baker` recipes: castle stone, slate, old planks, moss, wet/grime/wear and decals (cracks/moss/oil/leaves). Compare source stock procedural recipes before custom textures; source docs `mat.Painter` vs `gfx.Batch` limits important.

**Generation integration:** Bones `dungeon.Recipe` produces deterministic graph/shape/placed/solids/doors, `solve/check/notes` verify key paths. Do not generate a visually random "complete level"; start manual room and one seed. Map graph/doors/collision/spawns then choose approved mesh pieces and decorative placement from independent deterministic seed. Persist stable entity IDs, chunk static scenery, dynamic interactables separate. Ten seeds visual review and 100+ connectivity/collision tests only after kit/camera/combat looks good. Game camera and roof/occluder fade need verification on real room.

## 5. Live cel shading and real materials (Bones)

**P0 use the existing whole-game implementation:** pinned [style/README](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/style/README.md).
- `style art=cel line=3 cool=#7f86c8` in scene, `KitDesc {style:"cel line=3", …}`, `k.draw_as("cel")` / reset. Test stock PBR vs cel, clear-line or gouache. `show_styles` upstream has yard/valley/hall samples. This is a **source-verified built-in live shader system**, not a claim we've tested No Origin with it yet. Browser docs describe WebGPU/WebGL2 (latter experimental); verify both.
- Create versioned `assets/styles/no-origin.style` and WGSL through documented lookup. Use `look_light(q:Ink)` contract with albedo, normal, facing, shadow, lamps, cool/warm, rough, AO, emission, semantic material roles; `look_page(Page)` depth/normal outlines and air/effect hooks. Linear output and grade semantics differ from PBR; avoid double grading. Verify role mapping to external character GLB (hair/skin/eyes) before relying on it. Pinned docs even call out flat faceted faces losing lips/eyes under bright skin bands: don't wash the face white.
- Character/external contour working target 1–2px at 960×540, inner weaker, up to ~3px portrait, fade by distance/scale. Don't outline every brick, fine leaf, smoke or hair strand; ensure effect silhouette/HUD readability. Selective outlines, real depth/normal rather than generic screen luminance edge filter.
- Only if stock cel does not match agreed look: small source-controlled original or MIT derivative look shader with 2–3 broad light/value bands, colored shadows and subtle rim, hair/face masks; quantize summed lighting, never each lamp creating rings. Stable fwidth/stock `ink_cut` thresholds, no temporal shimmer or wet/pixel shimmer. Keep loops bounded. Do not accept runtime shader text from players, rooms, or untrusted model output; review/pin source.
- Exact pinned [mat docs](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/mat/README.md) describe surface WGSL and named presets, `paint.shader`, `problem/cost`, `surface(in:SurfaceIn)->Look`, decal and layers; **not the same as whole game style**. Use `gfx.Batch.add_maps` for instanced/static wall/floor/props and their LOD/lamp shadows (docs: no mat layers/relief/custom shaders there). Only special hero/materials need `mat.Painter` shader, documented late items unsorted; favor opaque ruby+emissive edge as reliable fallback to glass. Do not allocate a unique draw every brick. Keep persistent/stable instance orders, avoid uploading entire map every frame.
- `model.Ink` is offline CPU still and `engine/model/INK_IN_GAMES.md` says **nothing of this proposal built**; existing `style` is the real runtime implementation. Old No Origin `web/present.wgsl` is only the legacy Canvas2D post. Do not reinvent whole renderer or stack old edge filter on real cel.
- **Gate:** exact angle/seed/material/light and time, stock vs cel vs tuned, open 960×540 and 1920×1080 images, actual game camera and portrait with clean silhouette/hair/eyes/nose/lips, no excessive lines on masonry, no missing/black/magenta pipeline. Shader errors zero on real web/native builds; prewarm pipelines, no hitch in combat. If lack of GPU compute, select known fallback; no claim of compatibility from docs alone.

### Lighting/atmosphere

Refuge: warm amber windows/practical, cool blue dusk and atmospheric depth, cyan destination. Crypt: cold gate/distant light, warm attached hero lantern, gentle ambient/contact shadow; keep player silhouette readable in darkness. Combat: brief hue-coded ruby/violet/amber effect highlights; maintain non-color shape cue and gameplay danger area. Fix exposure comparing materials/styles; selected shadows and fog not all-screen bloom. Emissive accents need actual motivated nearby light/shadow; test on Low fallback. Use pinned `gfx.Frame` real lighting/cascades and selected lamp shadows, scene sun/sky AO/roof/room groups and optional baked bounce; no required real-time GI (WebGL2 fallback omits bounce per docs). Start 1–2 shadow casting lights per room, inexpensive contact shadow decals, cull/fade distant lamps. Fog layered foreground/midground/background; preserve combat/goal contrasts. Sharper metal and matte cloth different materials, texture details selective and broad. In film, material roughness and broad area keys + controlled emission/denoise reduce temporal sparkle; in game avoid ray tracing altogether.

## 6. VFX with original assets (real game)

Typed deterministic Blood events, not animation-frame hit detection. Windup → release → active → hit → recover; map VFX and SFX once to authoritative events. Telegraphed danger area crisp and visible against light/dark floors; identify friendly vs hostile by shape and motion, not color alone. Charge converges, launch/trail has direction, impact has short main silhouette and secondary sparks/decal. Preserve actual gameplay timing under low fps, avoid full screen flash/bloom/shock. Ambient effects are background texture not UI.

Initial set: Cinder charge/release/impact/embers, frost/growth counterpart, gate rune charge/open, dodge/hit, pickup/harvest, burn/poison tick, lantern/dust, shrine craft, boss warning. Ship 5–8 successful effects and broaden variants after review. Store seeds, owner/timeline, lifetime, attach socket, bounds/hit marker and low-quality fallback. Cull and kill on owner/scene unload; do not allocate indefinite unbounded emitters.

Pinned Bones `vfx` provides seeded recipes/particles, sprites/meshes/VFX layers, slash/beam/bolt/decal/flash/shake, `play`/`shoot`/`carry`/`tick`, review/refine/film tools. Whole-world drawn looks automatically style many particles (source docs note e.g. heat omitted and shock ring in cel; test). Run documented effect review tool: `tools/blood build vfx_demo.main -o build/vfx_demo`; `BONES_HEADLESS=1 BONES_SIZE=480x270 VFX_DO=review VFX=<preset-or-file> build/vfx_demo`. Review day/night and gameplay distance contact sheets; `describe/refine/film/frames`; save before/after and actual effects timing. Starting proposed caps: 100–300 particles each cast/hit, 25–60 ambient per visible zone, typical ≤3k active, ≤8k stress; WebGL2 docs cap 12,288 total but that is not a performance promise. Lower cosmetic particle count first, preserve telegraphs. Stress one/four/eight effects, camera and scene unload cleanup.

Offline Bloodshot for original high-quality effect plates (e.g. red rune burst, relic insert) only when it saves time. `--still/--stills --transparent` straight-alpha PNG for 2D documented; **Scene3D and EXR plates opaque** in the verified workflow, need matte/alpha pipeline test for 3D sprite export. Atlas with per-frame rect/pivot/bounds/hold/impact metadata and mip gutters; examine soft edges on light and dark, no halos. Distinct runtime VFX route remains Bones. Optional [Pixelfx](https://github.com/patch-gg/pixelfx) MIT source and [SpriteKiln](https://github.com/LucasJRamos/spritekiln) MIT code/only identified CC0 examples; verify output license, no unlicensed demo art/fonts. Separate No Origin sound pack remains independent; no protected music.

## 7. Bloodshot cinema/offline production

Use same approved asset master or explicitly posed static GLB for Bloodshot. Bloodshot can import named meshes/GLB/PBR textures and export static instances; validate origin/winding/axes/unit scale/material mapping and actual skin pose. **No assumption of Bones live rigs/clip/shader/LOD semantics transferring to Bloodshot.** Where animated import is not proven, use explicit pose exports for boards, or deliberately bake frames. Use actual Bones `seq` rigs/scripted camera/critic for playable room reveals and genuine gameplay capture. Native seq recorder documented AVI+PCM; browser recorder limited. Never path trace game frames in browser.

What Bloodshot is best for: 10–15s skippable intro, artifact/lore inserts, hero portraits, atmospheric backgrounds, effects and selected VFX atlas bakes, title/credits/short promotional shots. Use 2D/2.5D painted texture layers if they achieve higher quality: honest mixed-media with original illustration plus actual Bloodshot compositing, not a claim all illustration generated procedurally. Rendered 3D physical PBR is not the same as anime cel; match the runtime's broad values and role palette through matte materials, controlled light/texture, deliberate edge art, 2D plates/compositing. MSL-subset custom stamp ABI is different to Bones WGSL; no direct GLSL/WGSL paste. Need test actual portable lowering for custom stamp.

The seven-shot board story is useful: aerial refuge → crossing bridge → ward close → blue-hour mood → descent → traveler → pilgrim close. Replace hero/environment with approved asset versions rather than reshooting current geometry at higher pixel counts. Focus true face art, expression, scene framing and scale. Start on chosen stills and adjacent frames, then animate. For the official jam trailer, plan **at least 60 seconds total with at least 30 seconds of uninterrupted actual gameplay**, as required by [the official game jam rules](https://joinaigamejam.com/). Use Bloodshot only for short opening/title/artifact inserts or cinematic segments outside that uninterrupted gameplay, and clearly distinguish pre-rendered shots.

Render ladder: scout 480×270 or 640×360 24–32 spp; selected 768×432 or 960×540 at ~96–128 spp, fixed seed/bounded denoise, frame stable; 1080p only after lock. Appropriate surface roughness, broad area-light and controlled emissive highlights help reduce fireflies; test adjacent frames temporal sparkles. Avoid arbitrary high samples before improving painted maps/mesh anatomy. Props and character focus separate from aim, gentle DOF and motivated light; no hidden feet or camera behind walls. Source/pin, time/seed/layout/fps, shot list, grade and output receipt/hash for each. The software CPU time above is not Mac Metal timing; qualify Apple rendering separately. Previsual edit includes skippable still fallback rather than depending on heavy movie.

Verified actual reproduction (copy film source into checkout as supplied, native deps per tag):
```sh
git clone --depth 1 --branch v0.1.2 https://github.com/anomalyco/bloodshot
cd bloodshot
./scripts/bloodshot setup
mkdir -p src/examples/studies
# Copy noorigin_dungeon.blood to src/examples/studies/noorigin_dungeon.blood
./scripts/bloodshot build noorigin_dungeon
./target/noorigin_dungeon --size 768x432 --scale 1 --stills target/dungeon-storyboard --at 1200,4200,7200 --json
```
Use the included original village generator/GLB and source instructions, build `noorigin_surface`, render frames f0/f60/f120/f180. Source archive records native proof; do not call a standalone static sequence an animated cinematic. Inspect actual frame hashes or decoded neighboring frames for flicker; keep film outputs outside gameplay web bundle.


## 8. QA and browser budgets (proposed, to be measured)

| Gate | Initial acceptance criteria |
|---|---|
| Quality at play distance | Reference sheets and rendered hero/room at game camera. Grade 1–5 subject/goal read, character identity/anatomy, coherent shape/palette, surface/material differentiation, depth/lighting, effects/readability, game-size smoothness. No content scale-up before each passes reviewer. |
| Desktop WebGPU | 960×540/1280×720 60fps goal on real Apple Silicon WebGPU browser, median and p95 frame time (≤16.7 ms nominal, p95 <20 ms initial target, no repeated >33ms hitches), 1080p optional. Desktop native parity only after browser. |
| Low/mid/mobile | Verified 30fps at lower resolution/material/particles; WebGL2 if viable or state WebGPU requirement. Software Chromium correctness only, no performance claims. |
| Mesh/draw budget | Start ~100–200k *visible* tris, <100 draw groups, one room/hero/4–8 enemies/≤200 repeated visible props. Measure skinned vs static/draw groups separately at worst-case scene; optimize via instancing and culling before sacrificing hero quality. |
| Payload/cache | Target ≤10 MB compressed to first playable room, hero ~1–3 MB compressed, first room shared assets ~3–5 MB; actual cold/warm network/decode/loading/startup measurement. Start desktop `asset.Store` cache ≤256 MiB, lower Low; track GPU texture/mip/vertex memory, WASM heap and actual growth over 10 expeditions/load cycles. |
| Character/clip | Clean GLB round trip, correct bounds/scale/axis, no missing clips, consistent feet/pockets/socket transforms, initial <2cm foot separation test, no obvious sliding/anatomy/garment clipping or unsupported blend shape. Compare same animation timing at different frame rates. |
| Material & light | Swatch map semantics (linear vs sRGB, normal channel and tangent), per-tier mips/compression, no missing texture, harsh seams or halos. Stock and tuned look screenshot comparison. Hair/eye readability on all light states, no magenta/black shader or runtime shader pipeline hitch. |
| VFX | Day/night at actual camera, 1×/4×/8× cast stress, telegraph coverage matches actual hit volume, no lingering emitters, Low preserves hit/telegraph. |
| Scene | Snap pieces and independent collision/nav measurements; spawn start/goal reachable, doors/stairs clear, player camera avoids walls, no decoration blocks path. 10 visual seeds then 100+ structural tests. |
| Film | Actual PNG/decoded adjacent frames, source and exact render receipt. No temporal highlight sparkle on final clip, no cropped feet/face/lantern, no unexplained view inconsistency. Still reel explicitly labeled previsualization. |

### Reproducible tests

- Fixed camera/seed/time, grade preset, original source hashes, source and output counts by LOD. Turntable front/rear/three-quarter, hero neutral/expressions/held lantern/dodge and stress poses, material checker with white/colored light; play-size and portrait. Bones `model.check`/cost/turntable/compare and `gltf.check`/weight/report plus official glTF validator readback. Named axes/scale/witness cube, skeleton loops and clipping require actual render. GLB format checks don't prove beauty or clip/skeleton behavior.
- Review A/B sheets PBR → stock cel → tuned palette/line at identical pose camera. Browser quality rung and resized canvas, shader compile zero errors, UI stays sharp, WebGL2 experimental fallback and software correctness separately; repeat on physical Mac/GPU. Save screenshots + metrics/JSON to validation, including bad frames and why. User's eye and play-test gate, not only automated "looks okay".
- Geometry export commands from pinned Bones docs: `tools/bones model export NAME --save x.glb --lods "1,0.4,0.15" --atlas`; `tools/bones model export FILE.glb --list`; `tools/assets.sh info FILE`; `tools/assets.sh texture rock.glb rock.bc.glb bc`. Model and texture compression may differ by client caps; inspect loader warnings and actual skin/material results. Include/fetch intended graphics assets before build; browser build elides unused readers. Do not load new extension without rebuilding.
- Browser/tool commands in the official checkout (adapt `my_game` to production folder; actual No Origin commands **not yet executed**). Existing upstream roguelike starter headless proof doesn't qualify actual No Origin asset integration.
```sh
tools/blood pkg fetch
BONES_STYLE="cel line=3" SHOW_PLACE=0 tools/shot.sh show_styles build/cel-reference.png 200 1920x1080
tools/build-web.sh my_game
node tools/web-shot.mjs my_game build/web.png 60
# Require gpuErrors:0; inspect screenshot.
python3 -m http.server -d build/web/my_game 8000
# Compare browser ?gpu=webgl2 and ?gpu=software (latter correctness only).
BONES_QUALITY=0 tools/shot.sh my_game build/low.png 90
node tools/quality-trial.mjs my_game
tools/pack.sh my_game "No Origin"
```
Use the [pinned browser guide](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/skills/bones/references/web.md) for build/release flags. Unlike standalone legacy HTML, Bones WASM needs the asset directory served using HTTP(S). Test real hardware. No auto release or extensive CI for raw look-dev iterations unless separately requested.

## 9. Sequenced backlog with dependencies

| ID / Tier | Work; prerequisite | Deliverable / gate |
|---|---|---|
| V0.1 P0 | Preserve seven boards/stills/native films and receipts, isolated branch from main | Accurate offline/legacy differentiation, reproducible sources; no gameplay changes |
| V0.2 P0 | One-page style bible and original protagonist sheet | Agreement on reference, palette/shape, camera, hero scale, texture direction |
| V1.1 P0 | Texture/GLB/swatches in production Bones actual GPU scene (V0.1) | Correct normal/material/ground shadow, screenshots and gpuErrors:0 |
| V1.2 P0 | Stock PBR vs live cel and alternative style trial (V0.2,V1.1) | Compare same camera/seed/cel look, select default palette/line; no custom pipeline yet |
| V1.3 P0 | Hero candidate comparison (authored rig vs sculpt vs painted standee) (V0.2,V1.1) | Selected best style and viable rig; original refs/size/pose test; fallback decision if quality/time not met |
| V2.1 P0 | Anatomical hero with actual skin/UV/paint and LOD/sockets (V1.3) | GLB readback, front/rear/3/4/eyes/hands/coat evaluation; live game scale and close-up |
| V2.2 P0 | Idle/walk/run/cast/dodge/hit animated and event integration (V2.1) | Actual animation/feet/lantern/IK/clip and continuous sim events; approve 8 dirs |
| V2.3 P0 | Module kit and one authored corridor/room + bridge/ward (V0.2,V1.1,V1.2), parallel to hero | Mesh instances, floor/doors/stairs tests, approved materials/lights, clear path/goal |
| V2.4 P0 | One hero, one room, one foe/fight + Cinder/telegraph (V2.2,V2.3) | Real playable scene, performance/readability and feel gate. Stop expanding until good. |
| V3.1 P1 | Custom style shader only if stock cel misses target (V1.2,V2.4) | Small trusted WGSL look file, role palette, stable contours/eyes/face, browser validated |
| V3.2 P1 | Effect kit and variants, atlas fallback if needed (V2.4) | 5–8 polished effects, deterministic events and stress sheets with Low fallback |
| V3.3 P1 | Asset compression/culling/LOD/instance/initial load (V2.4,V3.1) | Actual size.txt/cache startup, desktop and Low measurements, physical Mac browser report |
| V3.4 P1 | Procedural generation uses original modules (V2.3,V2.4,V3.3) | 10 visual seeds then 100+ validated routes/spawns/collision. No random style drift |
| V4.1 P1 | Film uses approved rigged assets or explicitly posed/painted original plates (V2.1,V3.1) | Real native Bloodshot shot matching accepted styling with face detail, texture and lighting, asset import/pose verification |
| V4.2 P2 | Intro/motion/actual gameplay trailer (V4.1,V2.4) | Three neighboring frame proofs, skippable original sequence, and jam trailer with ≥60s total/≥30s uninterrupted real gameplay. Defer optional cinematics if play experience unfinished. |

Parallel work: hero and environment can proceed independently after shared scale/palette/reference locked. Effects proof can use standalone review tools while gameplay engineers lock event IDs. Film team refines shots/lighting separately, **does not invent incompatible lore/visual decisions**. Deadline: avoid advanced rig/cloth/character features until one core encounter good. Agent deliverables require asset source + render receipts + tests. Review actual images, not just successful compiles.

### Explicit non-goals / pitfalls

- No more raw tube/loft mannequin polish as final anime protagonist. Actual authored mesh/paint + styling; if not enough time, choose a strong painted standee rather than misrepresent a low-poly model as final.
- No full cinema GLB as runtime map, no Bloodshot in live loop, no full-scene per-frame uploads, no claim that offline CPU timings represent WebGPU. Asset masters bridge engines, not shader binaries or renderer reuse.
- No generic global post filter, ray-traced glass, huge bloom, arbitrary high resolutions/spp, or glowing every surface to hide bad art. Preserve calm visual hierarchy and crisp HUD.
- No new DCC/renderer/cloth solver merely to claim Blood purity. Offline authoring and baking okay; runtime remains Blood.
- No donor models/texture/font/music from unclear licenses. Preserve licenses/notices, provenance, output exceptions and jam rules. GPL-3.0 No Origin project + MIT tools do not automatically give rights to separate artwork/fonts; no copied game IP, recognizable music or extracted older game assets. User's original project context is not automatically authorization to include pre-jam content.
- No intermediate releases or changing main for experimental art; isolated branch before merge and only integrate approved/validated materials, actual gameplay and performance tests.

## 10. Verified primary references and open gaps

Exact Bones v0.11.0 commit `06a04713f02b0c316eb19b5cebb0fe0314963ed3` (read source docs; older upstream benchmark numbers are not measurements of No Origin):
- [Version changelog / Blood 0.0.28](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/CHANGELOG.md).
- [Implemented live style engine](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/style/README.md), [offline model & quality tools](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/model/README.md), [distinct unbuilt ink proposal](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/model/INK_IN_GAMES.md), [sculpt](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/sculpt/README.md).
- [glTF import, export, skins, LODs, atlas](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/gltf/README.md), [asset cache/pack/texture](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/asset/README.md), [anim](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/anim/README.md).
- [gfx renderer/materials/lights](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/gfx/README.md), [mat recipes and custom shaders](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/mat/README.md).
- [scene](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/scene/README.md), [dungeon](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/dungeon/README.md), [vfx](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/vfx/README.md), [seq](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/engine/seq/README.md), [browser builds and limits](https://github.com/spacemandev-git/bones-games-engine/blob/06a04713f02b0c316eb19b5cebb0fe0314963ed3/skills/bones/references/web.md).
- [No Origin main README baseline](https://github.com/PylotLight/NoOrigin/blob/2a1d1fb4233f47506f553e7f12269c46a93e61bd/README.md), [existing production roadmap](https://github.com/PylotLight/NoOrigin/blob/2a1d1fb4233f47506f553e7f12269c46a93e61bd/docs/ROADMAP.md), [legacy hero metadata](https://github.com/PylotLight/NoOrigin/blob/2a1d1fb4233f47506f553e7f12269c46a93e61bd/assets/hero.json), [legacy presentation WGSL](https://github.com/PylotLight/NoOrigin/blob/2a1d1fb4233f47506f553e7f12269c46a93e61bd/web/present.wgsl).

Bloodshot pinned v0.1.2: [version](https://github.com/anomalyco/bloodshot/tree/v0.1.2), [setup](https://github.com/anomalyco/bloodshot/blob/v0.1.2/docs/setup.md), [camera](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/camera.md), [geometry/GLB](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/geometry.md), [lighting](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/lighting.md), [iteration](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/iteration.md), [rendering](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/rendering.md), [grade](https://github.com/anomalyco/bloodshot/blob/v0.1.2/skills/bloodshot/references/grade.md), [editing](https://github.com/anomalyco/bloodshot/blob/v0.1.2/docs/editing.md), [portable stamp ABI](https://github.com/anomalyco/bloodshot/blob/v0.1.2/src/linux/stamp/README.md).

Earlier creator examples inspected in public source: [BloodshotWalk](https://github.com/rkumar-bengaluru/BloodshotWalk) Apache-2.0 scripted scenes v0.1.1; [BloodGrip](https://github.com/IchoTolotos/bloodgrip) MIT physically plausible camera supports, not a game runtime; [Bloodshot vs Blender](https://github.com/iamdega/bloodshot-vs-blender) MIT films with differing scene render durations on Windows 0.1.0, not a Mac guarantee. [Mokum trailer](https://github.com/jackdnl/mokum-trailer) visually interesting multi-shot project but nonstandard restrictions and huge (~50GB/90GB) pipeline storage; inspiration only, not reusable assets. Investigate released source, sample performance on our machine, respect every license; See [Bloodshot quality research](BLOODSHOT_QUALITY_RESEARCH.md) for the detailed online example comparisons, real commands and diagnostic matrices.

**Not verified:** actual No Origin Bones production rig/import/live cel/effects; physical Mac native/WebGPU/Windows/mobile fps/VRAM; WebGL2 parity; external artist GLB animation transfer to Bloodshot; 3D transparent matte/sprite bake; game-jam eligibility of any prior material. Source docs are design evidence, not validation. Keep these as explicit open gates.
