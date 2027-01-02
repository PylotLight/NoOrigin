# No Origin

**A cel-shaded 2.5D dark-fantasy survival/action RPG, in development.** Explore dangerous ruins, learn the properties of magic, create spells and return to a village that changes with your discoveries.

[Production roadmap and technical design](docs/ROADMAP.md) — engine migration, movement, animation, combat, rendering, VFX, spellcraft, procedural generation, tests and jam milestones.

[Production checklist](docs/CHECKLIST.md) — live status of every milestone and backlog task, with verification commands. · [Content design bible](docs/CONTENT.md) — world, characters, spell grammar, inventory, blueprints and loot as authored data. · [Art bible](docs/ART_BIBLE.md) — palette, shading/outline rules, material donors and asset budgets. · [Visual foundation pass](docs/VISUAL_FOUNDATION_PASS.md) — lighting, VFX, art and motion implementation with validation and the native/WebGPU qualification gates. · [Game quality audit](docs/GAME_QUALITY_AUDIT.md) — engine-fit priorities across 17 domains and measurable production gates.

[Golden-room production pass](docs/GOLDEN_ROOM_PASS.md) · new authored shrine, elemental FX, original sound palette, contact feedback, ice and quality controls.

## Play No Origin

[Live title](docs/TITLE_SCENE.md) · [Orravel, Vessan and Nereth surface route](docs/VILLAGE_SURFACE.md) · [Playable opening roadmap](docs/PLAYABLE_INTRO_ROADMAP.md) · [World naming](docs/WORLD_NAMES.md) · [Night lighting and fire](docs/NIGHT_LIGHTING.md) · [Terrain traversal](docs/TERRAIN_TRAVERSAL.md) · [Residents](docs/ORRAVEL_RESIDENTS.md).

The ordinary title **Begin** opens the walkable village and woodland path. Walk to the cave and press E near the door to enter Nereth. E near the entrance in the narthex returns to the village. The trail climbs about 6.5m; walk low steps and use Q on a suitable static ledge. Maren and Pell follow actual routines; T opens a nearby conversation and number keys or click choose a reply. Quest and crafting progression remain work-in-progress.

### Fight the lantern thief

Press **Enter** in the narthex to descend into the combat cell. Equip the shield with **3** and tap **F** as the club comes down to shock the raider. A shortsword cut (**6**) poisons him. Follow with a cinder shot (**5**, then **J** with Cinder selected) to ignite the poison. Two rime shots freeze him for a greatsword strike (**7**). Graphics settings include a **Blood and dismemberment** switch.

Run `sh tools/court.sh raider` for the freeze and shatter replay or `sh tools/court.sh counter` for the parry and poison sequence. See the [encounter notes and visual review](docs/LANTERN_THIEF.md) for timing and verification.

## Play the 3D movement test

On the configured Mac, run `NOORIGIN_COURT=1 sh tools/court.sh` from the repository root to open the original test court via the title. Enter starts play. Move with WASD or arrows and hold Shift to run. Move the mouse to face the cursor independently of travel. Click or press J to swing in that direction. Before the first mouse movement, the courier faces the direction of travel. C toggles the mantle and Esc pauses.

**F3** toggles the performance readout. **F4** adds recent p95/p99, GPU timing when available, quality tier and render scale. The Graphics settings tab has optional temporal antialiasing; Hits has camera shake and flash intensity. Every half second it shows average FPS, mean frame time and the slowest frame in that window. These are intervals between pictures, including presentation waits. They do not measure GPU execution time alone.

For a repeatable movement check, run `sh tools/court.sh replay`. The short sequence in [tests/courier.txt](tests/courier.txt) turns the courier across a sprint, strikes while moving, reverses direction, changes the mantle and swings from idle. Watch the boots during turns, the staff through contact and the lantern hand during recovery.

Use **1** for the staff, **2** for the sword, **3** for sword and shield, **4** for the bow **5** for the wand, **6** for the shortsword and **7** for the greatsword. Hold **F** or the right mouse button with the shield to guard. **Space** rolls. Weapon changes take effect between actions. Run `sh tools/court.sh gear` to replay [the equipment sequence](tests/gear.txt) at 1280×720. Check the bowstring around frame 99, the raised shield at 153, the sword at 238, the wand at 289 and the staff at 346.

Run `sh tools/court.sh footwork` for the [eight-direction and sword replay](tests/footwork.txt). The courier walks and runs around the compass with his aim held on the mouse. With the sword alone, press attack again late in recovery or within 19 ticks of finishing a cut to chain a rising return. Watch the boots, wrist and tip through frames 340–408. C swaps the mantle at frame 418.

Press **V** during play to adjust zoom, downward tilt, follow lag and look-ahead while moving. Scroll or pinch over the world to zoom with the panel hidden or open. Compare **Original** (100%), **Default** (120%) and **Close-up** (160%). Each preset also resets tilt and follow settings. **Hide** keeps the current view for this session. **Save view** makes it your starting view next time.

The current target is movement and readability in the ward court. E gathers, K inscribes, L casts, G cycles the grimoire, B and N open the book and journal, and Enter visits the experimental crypt rooms during play.

### Character animation

The native game loads [Ash](game/no_origin/assets/ash.glb), an original 29-joint skinned courier (21 humanoid joints plus eight independent scarf-chain joints). The [importer](game/no_origin/no_origin.blood) maps the skeleton into Bones and prepares both outfits. Material names beginning with `Mantle` mark removable clothing. Both variants share one animation controller. Bones adopts the named scarf chains for secondary motion; the belt lantern also swings from the character movement. The GLB stores geometry, materials and skin weights. In-game animation lives in Blood. `COURT_CLASSIC=1 sh tools/court.sh` selects the older procedural character for comparison.

Rebuild the model with `sh tools/courier.sh` from the repository root. This needs uv and Blender 5.3 on PATH (the source also builds on Blender 4.3). [The Blender source](tools/courier.py) writes the playable GLB and an editable `game/build/ash.blend`. To inspect the source model offline run `uv run --no-project --offline blender -b game/build/ash.blend -t 3 --python-exit-code 1 --python tools/ash_preview.py`. This produces a CPU render in `game/build/ash-preview.png`. The native replays show the cel shader, retargeting and equipment.

[locomotion.blood](game/no_origin/locomotion.blood) drives one Bones Walker from distance travelled after collision. It projects velocity onto the courier's forward and right axes, so the same ongoing step cycle supports strafing, diagonals and backpedalling. Tune the walk and run styles in `gait` and the turn response in `CourierMotion.turn`. [Weapon timings](game/no_origin/weapons.blood) use 60 Hz ticks. [Sword cuts](game/no_origin/combat_pose.blood) use a circular hand path with a delayed blade rotation, hip shift and a two-bone solve to keep both feet on their gait targets. The [sweep trail](game/no_origin/blade_trail.blood) interpolates seven simulation poses and starts on the rendered blade. The other weapon poses use seconds. Archery drives both arms, with the string following the drawing hand until release. [Equipment](game/no_origin/equipment.blood) attaches to interpolated palms for rendering and samples the current simulation pose for spell origins. Run `sh tools/court.sh check` after editing the rig or timing.

#### NPC cast and wardrobe lab

`COURT_CAST=1 sh tools/court.sh play` loads three original rigged character studies into the ward court: Maren, Pell and the Drowned Cantor. Press **Y** to compare their layered clothing without the outer accessories; press **X** to equip/remove Ash’s live simulated mantle and **C** to return to his fitted wardrobe. These characters are an art/rig comparison, not yet quest NPCs. [Character sources, portrait previews and Baku editing workflow](docs/NPC_CAST_ASSETS.md) · [Live cloth simulation and reproduction](docs/CLOTH_LAB.md).

#### Choosing assets

Keep one skinned courier for movement, equipment and costume changes. The tested Bloodrig 0.12 courier GLB had 68 joints and eight clips (idle, walk, run, attack, cast, hit, die and cheer). Its gear shares the character mesh. Using it as the player would still require separating the equipment and authoring strafing, backpedalling, guard, roll and weapon-specific actions. It remains suitable for offline character studies.

[Baku](https://github.com/anomalyco/baku) 0.7.5 with Blender 5.3 ran directly on Apple Silicon. An offline guard and jewel test produced a validated GLB with two materials and 212 triangles. This tested export only. Baku provides scriptable modelling tools and needs authored geometry or source assets. The playable weapons use Bones model recipes. For a replacement prop, use metres, put the origin inside the closed palm, point the shaft along +Y and the shield boss toward +Z. Bow tips sit at (0.154, ±0.71, 0) in bow space. Compare at gameplay zoom through the gear replay before adopting it. Record the source and redistribution terms for any third-party asset.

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
