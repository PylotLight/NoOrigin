# No Origin

**A cel-shaded 2.5D dark-fantasy survival/action RPG, in development.** Explore dangerous ruins, learn the properties of magic, create spells and return to a village that changes with your discoveries.

[Production roadmap and technical design](docs/ROADMAP.md) — engine migration, movement, animation, combat, rendering, VFX, spellcraft, procedural generation, tests and jam milestones.

[Production checklist](docs/CHECKLIST.md) — live status of every milestone and backlog task, with verification commands. · [Content design bible](docs/CONTENT.md) — world, characters, spell grammar, inventory, blueprints and loot as authored data. · [Art bible v0](docs/ART_BIBLE.md) — palette, shading/outline rules, material donors and asset budgets.

## Play the 3D movement test

On the configured Mac, run `sh tools/court.sh` from the repository root. This builds and opens the native Bones game. Enter starts play. Walk with WASD or arrows, hold Shift to run, press J to strike in your movement or facing direction, click to aim a strike, and press C to toggle the mantle. Try W+D toward the dummy from spawn. Esc pauses.

Press **V** during play to adjust zoom, downward tilt, follow lag and look-ahead while moving. Scroll or pinch over the world to zoom with the panel hidden or open. Compare **Original** (100%), **Default** (120%) and **Close-up** (160%). Each preset also resets tilt and follow settings. **Hide** keeps the current view for this session. **Save view** makes it your starting view next time.

The current target is movement and readability in the ward court. E gathers, K inscribes, L casts, G cycles the grimoire, B and N open the book and journal, and Enter visits the experimental crypt rooms during play.

### Set up another checkout

Use [Bones 0.11.0](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0), Blood 0.0.28, Bun, CMake and Xcode command line tools on Apple Silicon. Web builds also require compatible LLVM and lld (tested with 23.1.8). The launcher defaults to the temporary engine checkout at `/private/tmp/noorigin-bones-011`. For a persistent installation, set `BONES_ENGINE` to an absolute path in your shell.

```sh
export BONES_ENGINE="$HOME/.cache/noorigin-bones-011"
git clone --depth 1 --branch v0.11.0 https://github.com/spacemandev-git/bones-games-engine.git "$BONES_ENGINE"
(
  cd "$BONES_ENGINE" || exit 1
  export BLOOD_TOOLCHAIN=0.0.28
  bun install --no-save --ignore-scripts
  sh tools/fetch-native.sh
  bun --bun run sh tools/blood pkg fetch
)
sh tools/court.sh check
sh tools/court.sh
```

The launcher uses Bones' external workspace support. No manual copying into the engine is needed. `sh tools/court.sh web` exports the separate WebGPU game to `game/build/agent/court/web/no_origin/` with the default session. Serve that folder over HTTP. The web export still needs real browser testing.

## Legacy browser prototype

The current build is the original Ember Debt proof of concept, a browser-first tactical/crafting test with discrete steps. It confirms the core Blood/WASM rules and browser presentation; it is **not** representative of the planned real-time game or art direction. No Origin is the project name going forward. This is a new project, isolated from the previous Godot game or lore.

### Play the legacy demo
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

The production test uses a skinned 3D courier, procedural gait, upper-body staff sweep and a fixed orthographic camera. Bones' cel shader handles lighting and ink. The game bundles the referenced Bones 0.11.0 effect and sound recipes and the cel style with local lamp shading changes, under the [Bones MIT notice](game/no_origin/BONES-LICENSE.txt). The legacy demo stays on Blood 0.0.30.

Start with a continuous movement and camera/character/material test on one authored scene, then one telegraphed fight and a complete village–crypt–village loop. Do not scale procedural generation before the game feels and looks right. See [docs/ROADMAP.md](docs/ROADMAP.md) for acceptance gates, subsystem design and agent-ready tasks.

No deployed service or accounts. The repository uses GPL-3.0. Blood and Bones are external MIT-licensed dependencies.
