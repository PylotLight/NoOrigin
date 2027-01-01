# Ember Debt
A playable, original browser-first dark fantasy tactics / crafting prototype. Temporary project name; isolated from the previous Godot game or lore.

## Play
Open `web/index.html` directly in a modern browser. It embeds the verified Blood WASM and the original hero atlas; no server, account, network, or installation required. On supported Mac browsers, the renderer indicator in the desktop header reads **WebGPU · ink & grade**. If unavailable or device is lost, the game retains Canvas2D. To force Canvas2D: append `?renderer=canvas`.

For a local web server (recommended for a normal browser deployment):
```sh
python3 -m http.server 8080 --directory web
# Open http://localhost:8080
```

Controls: WASD / arrows move along projected world axes; hold to walk. E interacts on the object or its immediate neighbor. Space casts a spell against the guardian in range after crafting. R restarts. Touch directional buttons available at reduced viewport widths. No music/audio. Goal: village gate → gather emberroot → craft a cinder spell at the shrine → defeat guardian → return through the exit. Healing brazier in village restores health. Enemy moves in response to tactical steps; no autonomous real-time attack. The Cinder spell has a Manhattan range of four; line-of-sight is a future rule.

## Build and test
Pin [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30), exact build b47e811c. Install clang + wasm-ld (verified 19.1.7). Python3 and Node required only for build packaging and tests. Verify the compiler per upstream platform; Linux x86_64 official archive SHA256:
```text
634709a5df3dcea0b6922ad6d48c426cfe92987f1457c4a13e678ab4915cf1ab
```
```sh
BLOOD=/path/to/blood ./build.sh
node tests/core.mjs
# Optional browser E2E: install Playwright in your environment, then:
CHROME_BINARY=/path/to/chromium-headless-shell node tests/browser.mjs
```

The actual rules compile freestanding to WebAssembly with `blood build ember.step --emit cdylib --target wasm32-unknown-unknown --opt z --lto full`. The small compiled binary is already bundled. The JavaScript adapter collects controls, draws procedural shapes and animated hero sprites, formats HUD information, and sends all state transitions to Blood. No JS copy of the game rules.

## Architecture
- `core/game.blood` – authoritative deterministic pure Blood functions: map tile query, collision, health, position, gathering, crafting, enemy movement, spell, victory; fixed-size packed state passed explicitly via 64-bit WASM exports; seeded variations currently select one of two obstacle layouts (not a full procedural dungeon generator). WASM has no host imports. The browser can only call the exported state machine, not mutate gameplay directly during normal input.
- `web/index.template.html` – input, high-angle dimetric renderer, painter sorting, flat face shading, UI, animation, source of the standalone play file.
- `assets/hero.png + hero.json + hero-source.png` – original generated art, normalized 4 × 4 atlas, 128px cells, feet pivot (64,112), south/west/east/north rows, idle col 0 / walk 1,2,3,2 @ 8fps. No existing game content was copied.
- `web/present.wgsl` – real WebGPU fullscreen triangle with sampled source, luminance edge ink and warm/cool color grading. Browser initialization requests adapter/device, checks WGSL compilation, creates async pipeline, uploads Canvas2D scene texture and draws each frame. The scene geometry itself remains Canvas2D procedural polygons and sprites, **not full 3D rendering or native GPU world geometry**. This is a qualified GPU presentation path, not Bones.
- `tests/core.mjs` – executes the actual compiled WASM, checks two seeded complete quests, collision, missing interactions, out-of-range, defeat and reset; saves deterministic keyboard replays. `tests/browser.mjs` drives real Chromium keyboard input from these replays and captures screenshots.

## Engine decision and what next
This portable Blood WASM core + browser adapter is the qualified first implementation, not a promise that other engines cannot work. Bones v0.10.0 pins Blood 0.0.26 and requires newer LLVM >=20 for its supported WebGPU build scripts; its browser starter is a strong longer-term candidate, but its export was not independently qualified in the earlier research. b2d is also viable but WebGL2/JSPI browser platform, rather than WebGPU. Official blood-web 0.0.30 was reviewed, but its general UI protocol wasn't needed in this small zero-import WASM model, and is not shipped here. Current browser renderer is deliberately minimal to make game-specific testing cheap and rehostable.

Next: separate typed content tables, per-room seeded generation with connectivity verification, sprite/mesh asset manifest, a genuine geometry-rendering WebGPU pipeline (vertex/buffer batches, light/shadow shader, material palette), pathfinding, movement/action queue, animation cleanup, LOS, inventory + recipe data, local saves, richer objectives, dynamic procedural room transitions. Keep rules renderer-independent and only migrate the visual adapter to an engine once its Mac and WASM qualification passes.

No deployed service, no accounts, no external repo. Original prototype code and assets created for the project; no third-party runtime assets or framework code bundled. The upstream Blood compiler is an external build tool (MIT, see its own notices); project license choice remains with owner.
