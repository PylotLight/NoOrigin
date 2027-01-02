# No Origin — The Weeping Gate

Original code-authored Bloodshot storyboard: a white-haired lantern-bearing wanderer enters a layered Gothic dungeon and approaches a glowing gate. Three cuts:
- 1.2 seconds: establishing corridor and character approach
- 4.2 seconds: closer rear three-quarter lantern bearer
- 7.2 seconds: front three-quarter character portrait

This is stylized, deliberately faceted / low-poly 3D, not production anime character art. The character is modeled using tapered elliptical lofts, separate posed arms/legs, head and jaw rings, custom face features, angular hair-lock mesh triangles, folded coat panels, scarf, leather boots, strap/satchel and modeled brass lantern. Posed character only; no animated anatomical skeleton. The actor, stone architecture, metal gate, rune and lighting are original code-built geometry. No outside images or models.

## Build and reproduce

```sh
git clone --depth 1 --branch v0.1.2 https://github.com/anomalyco/bloodshot
cd bloodshot
./scripts/bloodshot setup
mkdir -p src/examples/studies
# Copy supplied noorigin_dungeon.blood into src/examples/studies/noorigin_dungeon.blood.
./scripts/bloodshot build noorigin_dungeon
./target/noorigin_dungeon --size 768x432 --scale 1 --stills target/dungeon-storyboard --at 1200,4200,7200 --json
```

Pinned Bloodshot v0.1.2, commit 51d990d40acee1a1f05b49c5e3b9806cad23548a, with its pinned Blood 0.0.23 toolchain. Film uses 96 samples per pixel, five-pass denoise, physically modeled area lighting with colored fog, fixed sample seed and grade. Tested on native Linux CPU tracer / software Vulkan host; supported macOS Metal path not independently tested.

## Production next step

This proves comparatively inexpensive camera/layout/lighting-style iterations with actual mesh geometry in Bloodshot. To achieve mature anime character/world artwork, use anatomically sculpted and rigged production meshes or original cel-painted image plates; add normal maps and hand-painted material textures, stylized light ramps and contour/edge pass; use actual close-up hero art reference sheets and revise model at turntable/facial scale before cinematic lighting. More render samples alone do not fix model quality.
