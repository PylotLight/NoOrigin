# Q1 — golden shrine architectural kit

The shrine is the first authored room demonstrating a consistent hand-designed dark-fantasy visual kit rather than a uniform field of floor tiles. The existing room graph and gameplay tags are unchanged. It has a cool wet pool at left, warm ceremonial marker and ward at right, and an architectural threshold as the far silhouette. This is a first production asset pass, not a claim of parity with the original concept board.

![Offline Blender material and geometry preview](renders/shrine-kit-blender-preview.jpg)

**The image above is an offline Blender preview**, with an illustrative water plane and no flame effects or old room boundary. The live shrine uses Bones' native water, actual flame VFX, camera and cel shader. Gameplay captures and verified native GI are the acceptance gates.

## Original art and reproducibility

Seven original modules are in `game/no_origin/assets/shrine/`: floor, threshold, basin, ward, brazier, ecology and backdrop. The source is `tools/shrine_kit.py` (Blender 4.3+). All modelling, textures and colour patterns were authored for No Origin, no external asset downloads or borrowed texture packs. The scene deliberately avoids increasing gameplay scope:

- Broad worn slate flags with varied clipped corners, nearly continuous central causeway and understated brass trim. An irregular gap is cut around the genuine native water basin rather than covering it with floor art.
- Double archivolt, dressed masonry, shallow pilasters and original inlaid glyph; flanking half-vault wings add height and age on the far plane. Existing rim collisions remain.
- Segmented water coping, dark damp slate, turquoise inlays, worn brass corners; no static ice proxy or false water surface in game.
- Ward relief and a real cup-shaped brazier, sculpted aged brass supports and coals, keeping the real flame emitter's anchor at 1.32m.
- Four asymmetric boundary ecology clusters, with root forks, lance leaves and shelf fungi. No blanket random plants, no canopy blocking the camera.
- A tile-free procedural damp-mortar `.mat` beneath the flags prevents double stone grids and keeps seams subtle.

All modules use a shared **512×512** atlas design: two-by-two dry slate, wet slate, aged brass and roots. Original broad variation, sparse directional grain and height-derived tangent-space normals; base PNG is encoded sRGB, normal/ORM maps are linear; packed glTF roughness/metallic channels; no painted AO baked in that would double-darken scene AO. Each GLB embeds its maps because the kit's assets are independent portable modules; this is a duplicated shared-design atlas, not yet renderer texture deduplication. Four distinct material regions use the same UV layout; emissive inlays and plant/coal accents are separate matte material classes. The pinned Bones glTF reader computes MikkTSpace tangents from mesh/normals/UVs. Material/lighting comparisons with the cel shader remain separate from this geometry preview.

| Module | Triangles | Material primitive groups | Size |
| --- | ---: | ---: | ---: |
| Floor | 5,848 | 3 | 803,904 B |
| Threshold | 2,288 | 10 | 586,768 B |
| Basin | 1,304 | 12 | 514,108 B |
| Ward | 392 | 4 | 442,660 B |
| Brazier | 1,436 | 5 | 512,220 B |
| Ecology | 2,280 | 3 | 577,144 B |
| Backdrop | 2,514 | 3 | 582,864 B |
| **Total** | **16,062** | **40** | **4,019,668 B** |

Each module uses <6,500 triangles, max 12 primitive groups, <850kB and three embedded 512² PNG maps. These are asset budgets, not measured GPU draws or frame costs.

```sh
blender -b --factory-startup -t 4 --python-exit-code 1 --python tools/shrine_kit.py -- --preview
python3 tools/check_shrine_kit.py
```

The generator validates each closed component's manifold edges before UV mapping, joins non-colliding decorative pieces by material, exports original GLBs and writes editable neutral `.blend` intermediate sources under `game/build/shrine_kit/`. The full generator run uses a fixed seed. `--only floor` optionally rebuilds a selected module; for a reproducible whole-room set use the default full build. The source is also editable through Blender or the Baku workflow described in [NPC_CAST_ASSETS.md](NPC_CAST_ASSETS.md). No authoring runtime or external assets are needed in the game.

## Collision and art integration contract

Ground/Level use a convex hull per imported GLB mesh. A naive merge by material would put a solid hull *across* the opening of the basin or arch. We therefore keep the basin's groups separate along its four sides and the threshold's groups separate by left pier, right pier and overhead ring. The offline validator checks the actual exported node mesh bounds do not bridge the openings. The dry paving, additional backdrop and ecology are tagged `ghost`. The native pool remains at (-1.55, -1.72), the ward at (1.95, -2.12), player arrival at (0, 3.2), threshold (0, -3.65) and the flame (2.5, -0.80); old room tags and cue names stay unchanged. Gameplay remains Ground-owned.

`art_tests.blood` now tests the genuine Ground loader and its actual physics rays: the central aisle is clear, the ray from above the native pool reaches the dug terrain rather than a solid GLB bridge, ghost tags are present and every asset exists. It compiles the new material too.

Use the actual game entry point and the deterministic shrine replay:

```sh
BONES_HEADLESS=1 BONES_DRAW=1 KIT_MENU=play BONES_SIZE=1280x720 \
  BONES_FRAMES=48 BONES_SCRIPT="$PWD/tests/shrine.txt" BONES_SHOT=/tmp/shrine.png \
  sh tools/court.sh play
sh tools/court.sh check
```

The replay is five Return presses through the existing standard expedition graph, then waits in the shrine. Must inspect the real frame and verify scene transition, no fallback material, and flame/current room lifecycle. On the Linux cloud checkout the actual game entry point built and launched on llvmpipe (software rendering). The full check command passed: 96 recipe validations, 75/75 motion/content/sim tests and 42/42 game tests (including the shrine physics-ray checks). The offline GLB budget and PBR/hull validator passed all seven modules. The same native executable ran the full 48-frame headless replay (draw disabled), traversed all five room transitions and exited zero. Shrine reported 27/27 things built in 470 ms; the two prior probe cascades opened. This verifies the actual game route and imports. An accelerated 14-frame replay also completed with drawing enabled, producing a [real native software fallback capture](renders/shrine-native-fallback.png), 640×360. It deliberately selects the no-compute renderer and the engine reports sky lighting in place of GI. Arrival effect and camera settling obscure the character, and the image is dark; this is import/render smoke evidence, **not** a hardware quality sign-off. The **pre-colour-correction** regular compute-capable llvmpipe run likewise completed the 48-frame route and captured a [real 960×720 frame with the prior BGI](renders/shrine-native-prior-bgi.png). The scene opened 27/27 things, with two probe cascades. Inspecting the embedded PNG found an actual colour-space defect: Blender packed linear albedo bytes instead of encoded sRGB, so runtime decoded the already-linear values again. Corrected all seven GLB atlases and added a dependency-free PNG pixel validator. The preceding capture therefore predates that correction and had crushed slate colour; arrival particles are disproportionate, and the spawn-centred camera crops the far architecture. These are explicit quality defects, not a pass. A matched 54-frame software fallback replay at 800×450 before and after the pixel encoding correction shows the atlas now reads as slate rather than nearly black: [before sRGB fix](renders/shrine-native-before-srgb.png) and [after sRGB fix](renders/shrine-native-corrected-srgb.png). The corrected replay exits zero and opens all 27 things. This demonstrates the colour-space repair even without GI; persistent arrival particles and framing remain visible defects. The input is saved in tests/shrine_settled.txt. See [validation log](renders/shrine-q1-validation.txt).

## Lighting qualification

The existing authored sun, ambient, fog, poolwash, warm torch light and shadow parameters remain unchanged. Because the new geometry affects probes and occlusion, `tools/rebake_gi.sh shrine` must succeed and the generated volume must be actually validated before replacing the old bake. An offline material preview is **not** a new GI bake. The 120-second cloud native bake attempt timed out while compiling the scene_view baking tool, before any BGI output was produced. The prior `shrine.bgi` SHA256 remains `afd844bf33ebfb65ee82606fda6349b4dcb2f88b1589ed7e8c81419d5c183012`; no probe file has been manufactured or overwritten. Lighting qualification is pending a real scene-matched bake. On Mac and production WebGPU compare the same camera at 100/120/160%, check ward/loot cues against flame and the wet pool, and profile actual frame passes. The graphics changes in Q1 do not certify the broader game-quality targets.

Further art gate: root and moss should be subtle at gameplay distance; compare projected shape and gradients at 120%. Add new room modules only after the shrine is approved, improve water/ice state rendering and camera occlusion separately, and deduplicate atlases if measured GPU/memory pressure warrants it.
