# No Origin — original NPC cast, editable character sources

![Three posed Blender studies of the new cast](renders/npc-cast-contact-sheet.jpg)

The first three distinct silhouettes from [Story](STORY.md) are now independently authored meshes rather than recolours of Ash. These images are posed Blender CPU previews, not live Bones gameplay or painted concept art. They are a **first production asset pass** meant to evolve toward the art bible: warm/cool palette separation, readable shape at the game camera, large cloth folds and clear role-specific props.

| Model | Story role / silhouette | Individually named outfit pieces | Triangles | GLB |
|---|---|---|---:|---:|
| Maren Holt | Older hearthkeeper, broad layered dress, swept silver hair / bun | wool skirt, hearth apron with pocket and stitching, shoulder wrap, keys | 8,304 | 474,052 B |
| Pell | Warder's apprentice, compact olive tunic, copper hair | short travel hood, apprentice overtunic, ledger satchel | 7,692 | 429,732 B |
| Drowned Cantor | Tall ritual guardian, pointed hollow hood, pale mask / luminous eyes | tidal vestment, ceremonial stole, shoulder cope, hood, votive bell | 7,496 | 421,656 B |

All three have 11 named skinned mesh nodes, a single rig, and 21 named humanoid joints with up to four normalised influences per vertex. These are the joint names and hierarchy expected by Ash's humanoid retargeter, without Ash's accessory chains. Their sources retain separate garment objects, packed original hand-designed procedural textile swatches, PBR roughness/metallic, UVs, and tangent-compatible normals. In-engine art direction is still a distinct lighting/material problem. The previews use matte warm key, neutral fill, and cool rim.

**Source and provenance**: Original programmatically modelled geometry, colour palette and textile patterns, authored specifically for No Origin. No donor GLBs, Mixamo/AI image textures, external models or fonts are packaged in the game assets. Preview labels use system DejaVu Sans fonts; no fonts are shipped. All committed character code and model deliverables follow the repository licence. The rigged models are in `game/no_origin/assets/characters/`; editable neutral `.blend` files are in `art/characters/`; the source generator, no-network validator and optional Baku editing module are in `tools/`.

## Reproduce the exact authoring workflow

Tested on Blender 4.3.2 (CPU, Linux).

```sh
blender -b --factory-startup -t 4 --python-exit-code 1 --python tools/npc_cast.py
python3 tools/check_npc_cast.py
```

The Python generator builds meshes in metres, weights the named skeletal joints, verifies closed manifold source shells and exports all glTF skin attributes. No animations are embedded; Bones owns animation playback. The `.blend` saves are neutral bind poses, without the stage or camera, and the previews are separately posed after export. Render PNGs and editable intermediate sources are under `game/build/npc_cast/`. Use `-- --only maren --no-preview` after the Blender script argument to regenerate one GLB rapidly. Copy a validated neutral `.blend` to `art/characters/` if updating the editable sources intentionally.

The bundled validator reads the actual GLB buffers: header/chunk lengths; asset bounds; one armature / 21 joint names; all expected outfit parts; no external images; no Draco/meshopt required; JOINTS_0 / WEIGHTS_0 / POSITION / NORMAL / TEXCOORD_0 for every primitive; finite attributes; normalized weights and valid indices. Triangle and file size budgets are <12k and <600 kB per role. The GLBs are also read successfully by the pinned Bones model inspector:

```sh
for role in maren pell cantor; do
  "$BONES_ROOT/build/model_demo" nodes "game/no_origin/assets/characters/$role.glb"
done
```

## Baku-first editing workflow (local machine)

The requested Baku tool is [Baku v0.7.5](https://github.com/anomalyco/baku/releases/tag/v0.7.5), command `ba`, which embeds Blender 5.3 and a persistent daemon. The official Linux-x64 release was downloaded, archive checksum verified (SHA256 `6fb277ebde27c2454645a63e68ce93a7a7e7de82766e4c98cf35bc5a19a32ac5`), and the CLI/schema inspected. Actual `session.ping` was blocked by this environment's Unix-socket permission (`CONNECTION_ERROR/socket_bind_denied: Operation not permitted`), so the shipped outputs are **Blender-authored, not Baku-generated**. The following calls use Baku's verified CLI schema, but need to be exercised on your Mac or another host with an allowed Baku daemon. The checked-in .blend sources are portable and designed to give Baku a better editable starting point than re-building shapes every round.

```sh
ba --version
mkdir -p "$PWD/game/build/npc_cast"
ba --session npc-maren session.ping
ba --session npc-maren session.open --path "$PWD/art/characters/maren.blend"
ba --session npc-maren scene.inspect
ba --session npc-maren scene.validate
ba --session npc-maren snapshot.save --name before-wardrobe
ba --session npc-maren script.run --path "$PWD/tools/npc_baku_edit.js" \
  --root "$PWD/game/build/npc_cast" \
  --params '{"material":"maren.Apron","roughness":0.76}'
ba --session npc-maren session.save \
  --path "$PWD/game/build/npc_cast/maren-baku.blend" --copy true --compress true
ba --session npc-maren asset.export \
  --path "$PWD/game/build/npc_cast/maren-baku.glb" \
  --format GLB --export_animations false --apply_modifiers false \
  --budget '{"triangles":12000,"total_bytes":600000}'
ba --session npc-maren session.shutdown
```

Repeat with the editable `pell.blend` or `cantor.blend` and explicit material names. The provided Baku JS script is a small wardrobe roughness editing helper that acts only on the specified material and returns its before/after value; broader shape/cloth changes can be made in Blender or Baku against the existing named objects. Keep Baku variation outputs separate from shipped binaries until validated. Use `asset.export` for skinned GLB exchange; the `export.glb` operation is designed for current evaluated triangle meshes and is not the right path to assume a preserved skeleton. Baku is not a game runtime dependency. Verify every Baku-exported model's skin, names and GPU budget using the same validator before replacing assets. The `--directory` and `--suffix` validator flags support testing a directory of these variation exports.

## Next production gates

- Check actual Bones actor adoption, rest pose axes, strides, turns and combat stance **at the game camera**, on Metal and WebGPU. The asset-only validator is not a gameplay test.
- Derive costume and colour swaps from the stable geometry and material naming, not entire Ash duplicates. Add level-specific adult civilians, warders and creature skeletons as needed.
- Add facial shape keys, expression silhouettes, layered hood movement, animated garment hems and hands with higher-definition silhouettes. Current eyes and face are fixed mesh shapes; robes deform with hips and upper legs, not cloth simulation.
- Exercise lower-limb clearance and two-arm motions in runtime before using an outfit on a combat enemy. Closed manifold shells may intentionally overlap at garment seams; the validator does not prove every posed garment has zero clipping.
- The glTF has multiple material primitives because clothing and props remain independently editable. Consolidate visually stable fabric atlases only after a real render profiler shows draw calls are material. Prospective material changes must not break per-role story palette.
- Build new characters against actual camera-sized captures, compare to reference board with silhouettes and composition, and reserve longer body/face modelling detail for cinematics. Never use a high-quality Blender portrait as proof of the gameplay renderer's quality.

## Integrated native game gallery

![Actual in-game NPC cast smoke capture](renders/npc-cast-court-smoke.png)

On the pinned Bones/Blood toolchain, the final combined check passed 75 pure + 41 native tests (116 total), including actual import, wardrobe variants and pose checks; 95 recipes parsed. The Linux native software Vulkan build opened the court, logged all three cast models successfully loaded and rendered 20 frames at 800×450. This is a hardware-independent integration smoke test, not a real Mac frame-rate or final art result; the onboarding caption partially obscures Maren in this capture. The native wardrobe control is `COURT_CAST=1 sh tools/court.sh play` (Y switches the separate outer garments; X switches to Ash's simulated mantle). Manual wardrobe/animation review on Metal and production WebGPU remains necessary.

### Wardrobe colour encoding correction

The initial wardrobe PNGs packed already-linearized numeric values into Blender's byte-backed images. glTF then decoded those bytes as sRGB again. The result was almost-black fabric under ordinary lighting. The source now packs the intended sRGB values directly; scalar material colours still use linear floats as required. The three GLBs and neutral Blender sources were regenerated with the same geometry, armatures and skinning.

The dependency-free checker now reads a representative pixel from each embedded base-colour image, against the authored palette. Maren's apron changed from (110,54,20) to (176,127,78); Pell's coat from (33,55,20) to (101,128,79); the Cantor's coat from (9,22,29) to (53,83,95). All three pass unchanged triangle/joint/mesh and weight limits. The contact sheet above is the earlier authored preview, not a capture of this change.
