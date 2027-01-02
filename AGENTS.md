# No Origin — Agent Guide

**No Origin** is a cel-shaded 2.5D dark-fantasy action/survival RPG written in the **Blood** programming language (`.blood` files) on top of the **Bones** game engine (`v0.11.0`, WebGPU/native + WebGPU/WASM).

## Tech Stack & Layout
- **Language:** Blood (`BLOOD_TOOLCHAIN=0.0.28` for the Bones game; `0.0.30` only for the legacy browser prototype in `core/` + `web/`).
- **Engine:** Pinned external Bones `v0.11.0` checkout (default `/private/tmp/noorigin-bones-011`, override via `BONES_ENGINE`). Do not edit files inside the engine checkout; inspect `engine/` there to learn Bones APIs (`kit`, `anim`, `phys`, `gfx`, `foliage`, `town`, `scene`, `vfx`, `ui`).
- **Active Game Packages (`game/`):**
  - `game/no_origin/` — main native/WebGPU game (`no_origin.blood`, `title.blood`, `village.blood`, `locomotion.blood`, `climb.blood`, `camera.blood`, `residents.blood`, `npc_gallery.blood`, `lighting.blood`, `performance.blood`, etc.) and assets (`game/no_origin/assets/*.scene`, `*.txt` model recipes, `*.vfx`, `*.glb`, `*.mat`).
  - `game/content/`, `game/motion/`, `game/sim/` — pure Blood gameplay/content/simulation packages (runnable without the renderer).
- **Legacy Prototype:** `core/game.blood` + `web/` is the older standalone WASM/Canvas2D/WebGPU demo (`./build.sh`, `node tests/core.mjs`).

## Build, Test & Profile Commands
Run from the repository root:
- `sh tools/court.sh check` — type-checks `no_origin` and runs all Blood unit tests (`motion`, `content`, `sim`, `no_origin`).
- `sh tools/court.sh` (or `sh tools/court.sh play`) — builds and launches the native macOS app starting on the title screen (Begin opens Orravel village).
- `NOORIGIN_COURT=1 sh tools/court.sh` — opens the training court instead of the village.
- `sh tools/court.sh replay|gear|footwork|cloth|climb` — runs deterministic scripted replays.
- **Bones CLI (profiling, screenshots, scene checks):** run inside `game/` with `BONES_PLACE` set to the matching `~/.cache/bones/place/*` directory (see `tools/court.sh`), e.g. `bones profile no_origin --env NOORIGIN_VILLAGE=1 --env KIT_MENU=play`, `bones screenshot`, `bones scene check`.

## Key Gotchas
- `anim.Move {}` defaults `forward` to `1.4` m/s (walking); always pass `anim.Move { forward: 0.0 }` for idle/standing actors.
- `kit.Kit.reveal(at, radius)` opens building roofs and dithers occluding walls while preserving shadows (call right after `film`/`follow`, before `drawing`).
- `kit.Level.pieces = .Some(ms)` slices first-time native level builds across frames to avoid freezing the window; keep `.None` in headless/agent replays for determinism.
