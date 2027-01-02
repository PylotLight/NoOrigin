# No Origin — Surface refuge look development
Original visual development asset, intended for the new No Origin game jam project. This is a
cinematic study, not a playable map, production-quality anime character asset, or final art direction.
The study was made with an authored procedural mesh generator in Blender 4.3.2, exported as GLB
with packed procedurally generated albedo PNGs, then rendered by **Bloodshot v0.1.2**
(commit 51d990d40acee1a1f05b49c5e3b9806cad23548a). No external mesh/texture assets
or image-generation model were used in these renders. Blender is the mesh authoring/export tool;
Bloodshot is the actual renderer, camera, environment and grade.

## Reproduce the supplied GLB
You do not need to build this again to render the film. The exact original GLB is archived in gzip parts under `../model/`; restore it by running `python3 ../model/restore_model.py village.glb` from this source directory. The restore validates the original SHA-256. To regenerate it
from the source script, use Blender 4.3 with bundled Python and NumPy:
```sh
blender -b --factory-startup --python build_village.py
```
This writes village.glb and the generated albedo maps in textures/.

## Render on Mac (native platform toolchain)
See Bloodshot's pinned [setup](https://github.com/anomalyco/bloodshot/blob/v0.1.2/docs/setup.md)
requirements. Do not use a different Blood compiler version to build this vintage of Bloodshot.
From this source directory after restoring or regenerating village.glb:
```sh
export STUDY="$PWD"
git clone --branch v0.1.2 https://github.com/anomalyco/bloodshot.git
cd bloodshot
./scripts/bloodshot setup
mkdir -p src/examples/studies target
cp "$STUDY/noorigin_surface.blood" src/examples/studies/
cp "$STUDY/village.glb" target/noorigin_village.glb
./scripts/bloodshot build noorigin_surface
BLOODSHOT_SPP=112 ./target/noorigin_surface --size 768x432 --scale 1 \
  --stills target/refuge-plates --at f0,f60,f120,f180 --json
```
The study was actually tested with the pinned Linux Bloodshot toolchain and CPU fallback, not
on a Mac. Mac with hardware ray tracing should be much faster, but timing is not measured.
For interactive lighting edits start with 12-16 samples and 480x270, then change samples and
resolution independently. Try 192 spp and 1280x720 on the Mac for stills if needed.

| Frame | Shot |
|---|---|
| f0 | high-angle establishing view; read village silhouette and layout |
| f60 | low bridge crossing; read the path and landmarks |
| f120 | courtyard / ruby ward detail; reveal the gate |
| f180 | same bridge camera at blue hour; lighting comparison |

The two bridge views have identical camera and geometry. Only sky/key, practical light power,
and fog/grade-related exposure differ. This is intentionally not full animation; the 60fps timeline
just provides frame-selectable camera cuts. The storyboard can hold one high-quality image per shot.

## Art / runtime distinction
- Geometry: layered shingles, eaves, porch timbers, stone blocks with bevelled edges, lantern
  cages, window boxes, cobblestone path, organic tree clusters, brass sigil, glowing threshold.
- Maps: tileable color maps for plaster, timber, earth, stone, foliage, fabric and slate. This
  version uses material/color variation and world-projected UVs, not high-frequency baked normalmaps.
- Lighting: warm directional dawn vs. cool twilight with local lantern practicals, analytic
  aerial fog, native path-traced indirect light and denoise. The grade preserves shadow hierarchy.
- Geometry here is deliberately authored as material batches and does not contain game collision,
  rigging, LODs, streaming or navmesh. Do not drop the whole combined mesh into a playable scene
  unchanged. Split modular houses/props and build game collision/LOD separately.
- Next look-development step: proper artist-grade character mesh, hand-painted normal and
  roughness atlases, stylized authored material bands and outline passes, art-directed foliage,
  terrain blending and nonuniform scene composition. Path-trace sample count cannot add missing
  art detail. This GLB can be useful as a mesh donor or lighting reference for Bones, but identical
  materials/camera across renderers are not guaranteed.
