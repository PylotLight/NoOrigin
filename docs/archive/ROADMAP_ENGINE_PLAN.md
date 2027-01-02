# Archived engine and feel-lab plan (superseded)

Earlier pre-Bones migration planning, retained for technical reference only. Its status, controls, architecture proposals, pacing and ordering are not current. Use [the active roadmap](../ROADMAP.md).

**Status:** Design and implementation plan, 2 January 2027. Not yet implemented.
**Target:** a browser-first, Blood-native, real-time 2.5D dark-fantasy survival/action RPG with cel-shaded environments, expressive characters, and learnable, composable magic.
**Jam target:** a complete, polished 30–45 minute experience, not a sprawling tech demo. Public name: **No Origin**.
**Baseline reviewed:** `0a717a8c1fa6b6e9e83b8725b7e49284db24a366` on main (the original Ember Debt prototype). License in repository: GPL-3.0.

**Sections:** [Current state](#0-whats-next-in-one-sentence) · [Player experience](#1-the-concrete-player-experience) · [Engine](#2-engine-decision-and-migration-contract) · [Movement](#3-making-movement-feel-like-a-real-game) · [Animation](#4-character-art-and-animation) · [Combat](#5-real-time-combat-and-game-feel) · [Visuals](#6-the-visual-world-cel-shaded-25d-not-a-board) · [VFX & audio](#7-effects-and-audio) · [Magic & crafting](#8-magic-survival-and-crafting-the-game-within-the-game) · [Procgen](#9-procedural-worlds-with-authored-quality) · [UX](#10-hud-ux-narrative-and-accessibility) · [QA](#11-engineering-quality-and-iteration-workflow) · [Milestones & backlog](#12-phased-roadmap-with-exit-gates) · [Sources](#13-sources-to-keep-open-during-implementation)

## 0. What's next, in one sentence

Replace the throwaway isometric board and discrete-step interaction with a genuine fixed-camera action game using Bones; make **one beautiful room, one believable character, and one satisfying fight** work on Mac WebGPU before generating more content.

The existing browser build is a valuable test fixture, not the intended presentation. Don't polish polygon huts or add eight more board layouts. It proved that Blood can own gameplay, WASM can run in a browser, and a player can complete an expedition. Preserve those outcomes while changing almost everything a player sees and feels.

### Audit of the current repo

| Area | Actual current implementation | Production replacement |
|---|---|---|
| Rules | `core/game.blood`, a packed u64 state, four movement commands, fixed interactions, instant kill spell | Typed sim state, real-time ticks, action timelines, health, projectiles, resources, recipes, events |
| Movement | Four direction discrete cells; JavaScript repeats every 145 ms and interpolates 125 ms | Continuous 8-direction normalized input, collision sweep/slide, acceleration, braking and analog control |
| World | 14 × 10 bounded grids, two scenes; seed % 2 moves two pillars | Authored village and crypt first; room graph plus validated procedural expedition generation later |
| Camera | Fixed projection of entire board, no camera follow | Orthographic angled follow camera with a continuous level, occluder fades and room reveal |
| Art | Canvas2D triangles/houses, four-direction 512px hero atlas, 8 fps walk, no combat animation | Cohesive cel shaded illustrated geometry, rigged animated hero (or proven high-resolution standee fallback) |
| Rendering | Canvas2D scene uploaded to WebGPU for full-screen WGSL post only | WebGPU-rendered 3D geometry/materials, depth, shadows, particles, plus a crisp HUD |
| Combat | Guardian responds only to steps; instant range-4 Manhattan kill, no LOS | Autonomous tick-driven enemy, windup/active/recovery, swept attacks, LOS, dodge, feedback |
| Crafting | Single boolean emberroot → Cinder, fixed shrine | Discovered essence/form/modifier recipes, resource economy, real environmental interactions |
| UI | Debug dashboard next to game, persistent labels/buttons | Full canvas; brief context prompts; HUD + inventory/spellbook/pause menu |
| Tests | Actual WASM BFS searches for winning and defeat paths; browser replay | Retain old tests until replacement passes equivalently; expand into fixed-tick replay, collision, damage, generation, visual and perf tests |
| Build | Blood 0.0.30, clang/lld 19, standalone HTML generator | Separate pinned Bones/Blood production build; preserve old build instructions |

### Pillars and design constraints
1. **Knowledge is progression.** Observe a creature or material, learn a property, combine properties into a spell and apply it to a new obstacle. The strongest moments occur when a player discovers a rule, not a number.
2. **Risk and meaning.** Light, supplies, and a route home matter. The village is a place the player wants to preserve, not just a menu between runs.
3. **Deliberate, tactile action.** Combat responds quickly, while attacks have intelligible commitment and recovery. Skill and experimentation beat repetitive gear inflation.
4. **Illustrated dark fantasy.** Cel shading, rich silhouettes, warm sanctuary/cool dungeon contrast, anime-like character expressiveness; no pixel-art aesthetic, generic photorealistic assets, or board-game UI.
5. **Small, interconnected systems.** Each new essence, enemy, and object should interact with existing rules. Content is designed in reusable pieces.
6. **Runs anywhere, no server required.** Browser is the first-class submission surface; desktop Mac and Windows can share game code. No runtime LLM, online account, asset marketplace dependency, multiplayer or open world for jam.

Working narrative proposition, subject to creative review: something has erased parts of the world's history and natural order. A survivor explores deeper chambers to recover the language of physical phenomena; their village restores a ward through that knowledge. Keep themes broad until the story is authored. Do not import pre-jam Godot or Fathom material without organizer clearance.

## 1. The concrete player experience

### First five minutes, our first playable vertical slice
- Spawn on a cobbled lane outside a modest village workshop, camera already framing hero and destination. Lanterns, wind, drifting leaves and NPC movement establish life immediately.
- Walk freely with WASD. Hold Shift to sprint, Space to evade, click to aim/attack. The camera follows softly; buildings behind/above the hero become translucent if needed. E opens the workshop or talks to a keeper.
- Learn one basic elemental casting form from a small practice target (not a long tutorial). Leave through a real doorway; transition into a dark crypt, no abstract grid.
- Notice blue-green roots and wet ground; gather a sample. Examine a wall inscription or enemy corpse for a new property. A compact spellbook offers an obvious new combination, but the player can experiment.
- A creature clearly telegraphs a lunge. Dodge, cast, see the projectile collide with the creature, hear/see a sharp impact and watch a short stagger. Use a second application of the same element to open a passage or control the environment.
- Return through the exit, restore a small section of the village ward and see a real change in light, NPC dialogue or accessible area.

### Full jam arc (proposed 35–45 minutes; verify timing with unknown players)
| Segment | Approximate share | Goal |
|---|---:|---|
| Arrival + practice | 4–5 min | Teach movement, interaction, spell and narrative stake |
| Expedition one | 7–9 min | Roots, ward, guardian; return with useful knowledge |
| Refuge interlude | 3–4 min | Spend supplies on healing/gear or repair, craft next spell |
| Expedition two | 8–10 min | A non-linear crypt branch; frost/water and environmental puzzle, new enemy |
| Refuge and final preparation | 3–4 min | Familiar NPCs change; commit to spell kit |
| Final deeper room + escape/return | 9–12 min | Boss using learned rules, satisfying resolution |
| Ending | 2 min | Show consequence of restoration; allow replay using another seed |

This is a run with beginning, middle, end. Add replayability through seeds, routes and spell builds after first-time completion. Don't present a greybox as a finished game or artificially pad playtime.

## 2. Engine decision and migration contract

**Preferred production foundation: [Bones 0.11.0](https://github.com/spacemandev-git/bones-games-engine/releases/tag/v0.11.0), commit `06a04713f02b0c316eb19b5cebb0fe0314963ed3`, MIT.** Its documented pin is Blood 0.0.28; do not assume the old standalone project's 0.0.30 code/build flags are compatible. Verify the game compiles in the chosen pinned workspace.

Evidence from earlier qualification: the pinned official `start_rogue` built into real browser WebGPU with LLVM 23.1.9, package fetch and source check passed, actual keyboard-driven gameplay ran in Chromium using software GPU, no browser errors. The standalone prototype also used WebGPU's real post shader (the owner's screenshot confirms its WebGPU status on Mac). **The Bones starter was not yet run on the owner's physical Mac, and the proposed custom 3D/cel-shaded scene has not been validated anywhere.** Upstream describes large capabilities; these are integration candidates, not a claim No Origin has them today.

### Which starter and why
- Take [start_third](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/games/start_third) as the production scene/3D character wiring donor, not its third-person camera or game story. It already shows Kit, Level, Hero, physics, movement, sound, prompts, hooks and a real village scene.
- Read [start_rogue](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/games/start_rogue) for its pure-rule separation, enemy anticipation, dash, collision, procedural levels and tests. Its pixel renderer and combat balance are not the style target.
- [Kit](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/kit/README.md) wires input, camera, physics, assets, effects, settings, HUD and deterministic tick stepping. Do not create new abstractions for routine engine features.
- [Stage](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/stage/README.md) is useful donor for a complete outdoor scene and interpolation, not required as a second renderer.
- Keep [sprite/standee](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/standee/README.md) as a time-boxed alternative for high-resolution original characters placed in 3D, not pixel sprites. Unproven clipping, lighting and smoothing require test.
- Bloodshot is an offline art/VFX/baking tool, not the runtime game engine. Blood-sound/Bones mixer are optional offline/original SFX sources. b2d uses a different browser rendering route (WebGL2/JSPI), so avoid maintaining two engines.

### Gate E0: renderer/engine lock (one focused spike)
1. Checkout exact engine tag/commit; preserve license and attribution; pin all compiler/dependency versions. Keep engine code external or in explicit vendored dependency, never embed unreviewed moving main.
2. Run upstream `tools/blood pkg fetch` and `tools/blood check games/start_third`. Build `BONES_THREADS=0 tools/build-web.sh start_third <output-dir>` (path is relative to engine unless absolute). Prefer Node 20.14+, verified LLVM/lld 23.1.9; upstream notes 23.1.8+ avoids earlier 23.1 bug. Follow pinned README for Mac Xcode CLT, Node/CMake/lld selection. Use engine docs for native build; no new compiler guess.
3. Build first actual NoOrigin game inside an engine game workspace (scaffold via documented `tools/bones new no_origin --kind third` once the toolchain is ready). Place a character, ground, two wall props, one point light, an orthographic camera. In production code use No Origin title; internal package identifier can be no_origin.
4. Serve an actual generated web folder over localhost; run on physical Apple Silicon Chrome and Safari if supported. Verify adapter, WebGPU pipeline, resize, device lost/recovery, soft shadows, textures, depth, input, audio user gesture, game loop/replay. Test native Mac and Windows packaging later. Do not enable unsafe GPU flags for the owner's normal use; those are for headless software test only.
5. Capture matching 1080p before/after frames, 10s walking, frame timing and memory. If shadow/render bugs: reduce complexity first, don't quietly fall back to Canvas. If 3D engine integration blocks >1 day, use a high-res sprite-in-3D or non-pixel 2D WebGPU route with Bones; preserve same simulation inputs. Document any fallback separately, then decide once.
6. Build a second simple output to verify reproducibility on fresh checkout. Only when E0 passes use Bones for all new content. Mark standalone adapter legacy; keep accessible with its original tests while production stabilizes. No repo-wide rename/overwrite of generated artifacts during docs-only milestone.

### Proposed repository shape (not files that already exist)

```text
NoOrigin/
  README.md
  docs/ROADMAP.md
  docs/ART_BIBLE.md               # later; exact art assets + palette sheet
  docs/DECISIONS/                # short adopted engine/physics/render choices
  core/                         # legacy prototype until migration complete
  web/                          # legacy standalone adapter
  game/                         # first-class Blood package(s), copied/staged as engine game
    sim/                        # world, tick, IDs, input, movement, inventory, spell, combat, enemy, quest
    host/                       # Bones adapter: physics/nav, renderer, input, audio, save
    view/                       # camera, anim binding, materials, HUD, particles
    content/                    # authored IDs, action/recipe definitions, room templates
    main.blood                 # startup / fixed update / draw entrypoints
  assets/
    source/                    # original authored art/recipes and provenance
    runtime/                   # GLB, atlas, meshes, textures, VFX, audio; generated by tools
  tests/                        # legacy plus production unit/integration/replay
  tools/                        # pinned bootstrap, asset pipeline, scene/test capture, packaging
```
Treat as a design layout: match the pinned engine package/workspace rules in E0. If engine requires `games/no_origin` directly, choose a reproducible overlay/checkout staging script instead of pretending packages compile in an arbitrary layout. Repository should own No Origin code/asset sources, not a sprawling engine fork. If an engine fix is necessary: isolate small patch, tests, upstream version; don't silently modify installed tools.

### Architecture

```mermaid
flowchart TD
    I[Input: keys / pad / pointer] --> A[Tick input snapshot]
    A --> S[Blood simulation: 60 Hz]
    C[Content and seeded room graph] --> S
    S --> P[Collision / phys + nav adapter]
    P --> S
    S --> Q[Ordered gameplay events]
    S --> SS[Previous and current render snapshots]
    SS --> AN[Animation and camera interpolation]
    Q --> FX[VFX and sound routing]
    Q --> UI[HUD and journal]
    AN --> GPU[Bones geometry / shadows / WGSL]
    FX --> GPU
    GPU --> UI
    S --> SV[Save / replay / debug hash]
```

- One authoritative state. Use generational entity IDs, stable content IDs, typed records instead of ever-expanding bit packing. Use plain Blood data and the [logic](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/logic/README.md) state/IDs/columns/RNG/queue/recorder capabilities where validated.
- At fixed 60 ticks/s: read input snapshot → update intents/status/cooldowns → move physics/AI/projectiles → resolve hit/interactions → inventory/quest transitions → flush entity adds/removals → emit events → snapshot/hash. Separate level transition transactions. One simulation clock; presentation uses previous/current interpolation.
- Pick a deterministic seed stream per room, loot, enemy and cosmetics; debug draws must not change gameplay RNG. Record input per tick; do not record purely cosmetic particles. Use integer ticks/quantized comparisons and deterministic update order; test cross-platform rather than promising bit parity prematurely.
- On browser suspension, clear held input and pause; bound accumulated time (e.g. 4 catch-up ticks then pause/resync without a huge dt); never simulate a tab's sleep as combat. Step one frame in debug.
- Use engine physics if it is proven on the target; keep narrow interfaces for casts/sweep/collision results. Test headless using the same collision representation or a separately tested deterministic abstraction, not a second set of gameplay rules. Engine renderer should never be able to award damage or items.
- Event contracts: Tick, actor ID, event ID, position/normal, type, severity, content ID, payload; events like StepContact, CastStarted, SpellReleased, HitConfirmed, HitBlocked, DodgeStarted, Pickup, KnowledgeDiscovered, DoorOpened, QuestChanged, Death, RoomEntered. Visual and audio effects use event IDs; repeated frames cannot double play.

## 3. Making movement feel like a real game

Realistic here means **grounded, responsive and believable**, not photorealism or slow cumbersome locomotion. Our goal is a fast action RPG control feel with a visible sense of weight.

### Controller
- World axes +Y up, ground X/Z, metres (Bones convention). Input screen-relative (W moves up on screen, not diagonal towards a world corner). Project camera right and forward onto plane, normalize. Analog deadzone ~0.15 radial, rescale; no faster diagonal movement. Aim via orthographic view ray hitting walkable ground, fallback to last valid facing when pointer crosses unprojectable UI. Keyboard-only supports last-input-direction casting. Gamepad twin-stick later.
- Continuous desired velocity, not new cell on keypress. Initial tuning in metres/s: walk 2.0, combat run 3.8, sprint 5.2; accel 22–30 m/s², stop 28–38 m/s², angular max ~720°/s; aim facing independent from movement when casting. Starting values only, expose debug sliders and tune the feel in a room at gameplay camera distance. On pressing direction, start acceleration immediately; animation cannot prevent movement.
- Physical hero collider: capsule radius 0.30–0.35 m, roughly 1.6–1.8 m tall, data-driven; test stairs/platform seams. Ground horizontal acceleration only, slope max ~35°, step height ~0.20 m. Sweep desired travel, slide tangentially on wall, limited iterations, resolve overlaps boundedly, never teleport across doors. Use [phys Character/World](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/phys/README.md) where supported. Don't drive actor simultaneously through both physics and animation root motion.
- Input edges are queued once at tick boundaries; held keys repeat movement, not every attack by default. 80–120 ms action buffering; status/menu/scene change/focus loss clears held/queued edges. Stable interaction choice from distance, angle, LOS and priority; show exact label only while in reach. Don't scroll browser on game keys while canvas is focused.
- Dodge (Space): commit to direction (input fallback aim/last facing), ~0.20 s / 2.0 m, short explicit invulnerability window only during mid-dodge; 0.35–0.5 s recovery/cooldown and stamina cost. Swept collision, no dodge through solid walls, no clipping around corners. Dodge cancel rules defined centrally with action timeline; resource/locks clarified on HUD. Dash animation reads actual travel distance.
- Preserve controllability when hit: small knockback or stagger, avoid long stun-lock; capped speed/impulse. Player does not bounce uncontrollably off bodies. First prototype foes have gentle separation, not ragdoll collision.
- Camera follows render-interpolated player anchor. Use orthographic fixed yaw ~45°, elevation 50–60° with ~15–18 m world vertical span, no orbit controls; choose framing from actual screenshots. Critically damped follow ~0.12–0.20 s, look-ahead small bounded aim/input offset ~1 m, no idle drift. Snap on room change, no travel between distant coordinates. Constraint to room/level extents, no view of empty void. Screen shake independent of movement aim, default subtle, reduce-motion toggle. Test corridor and overlapping roofs.
- Doorways, steps, fences, destructible props have shared visual/collision proxies; no invisible collision. Facing and animation velocity come from actual resolved position delta, not intended input, so walking into a wall doesn't moonwalk.
- Debug overlay: sim frame/tick count, input vector, ground normal, current vs desired velocity, collision hull, nav/LOS rays, action window, foot contact, camera anchor and render scale. Hide in shipping build.

### Movement acceptance
- 100 repeated starts/stops/turns at 30, 60 and 120 rendered fps, same outcome for identical tick input; distance diagonally within 1% of straight; stop on release with no extra cell step.
- Traverse hall, narrow doorway, corner, stair, slope, bridge; hold into wall then strafe; no clipping/stuck, no excessive foot sliding. Dodge into corner stays legal.
- No held movement after blur, pause or unmount. UI keyboard focus is respected. Key rebinding and gamepad dead zone do not change sim contracts.
- Measure input-to-first-visible response on 60Hz hardware (target <60 ms median), capture side-by-side video with input overlay. Test with real humans: "did stopping and dodging feel immediate?" not just fps.

## 4. Character art and animation

### Decision: 3D rigged characters in a 2.5D game
A fixed camera and planar gameplay do not prevent us using skinned 3D meshes. They solve changing facing, perspective, dynamic lighting, animation blending, equipment and pose reuse much more cheaply than asking AI for hundreds of independently drawn sprite frames. Geometry can be simple and art-directed. We are **not** building a free-camera 3D open world.

Compare two short tests using the established white-haired/red-scarf/lantern-bearing silhouette:
- **A (preferred):** Bones [cast/figure](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/cast/README.md) generated silhouette, begin with painted/facet looks per [character guide](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/docs/CHARACTERS.md), custom textures/accessories as needed. Evaluate in game view, not portrait closeup. Bone/gait/clip APIs directly supported. If generic anatomy looks wrong, bring an original stylized low-poly GLB with the same motion contract. [gltf](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/gltf/README.md) imports meshes, skeleton and animations; test an actual skinned mesh, clip and material, not only static import.
- **B (fallback):** original 8-direction high-resolution standee atlas, feet pivot fixed, consistent proportions, shader lighting and occlusion, smooth sampling. Existing 128px cells / four directions are an art silhouette reference only; they have no attack/reaction frames. Bake from a single rig to retain pose/scale; Bloodshot or Blender can bake if an engine export route cannot. Test whether standee supports chosen smooth illustrated look; upstream describes pixel-art defaults, not automatic HD anime support.

Commit to one runtime approach after viewing same camera, move/turn/attack/hit test with same scene. Don't maintain a full dual asset pipeline.

### Locomotion and animation implementation
Use [Bones anim](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/anim/README.md): rigs, compressed clips, mask/additive layers, `bake_stride`, procedural `Walker`, state-machine blend, retargeting, foot and hand IK. With cast, animation can run on movement state; authoritative physics supplies position. A solver can follow physics (documented Walker.follow); validate API in pinned source. Never both advance a character by clip root and by physics on the same axis. Start with in-place clips/foot planting; only allow root delta on specific authored moves passed through collision.

| Graph state | Required clip/behaviour | Transition |
|---|---|---|
| Idle | subtle breathing, scarf/lantern secondary movement, blink occasionally | Move immediately; blend ~80–120ms |
| Walk/jog/run | directional locomotion from actual velocity, phase-preserving gait blend | Continuous speed blend, 120–180ms; preserve planted foot |
| Start/stop/turn | weight shift, braking step, responsive heading | Short 3–6 ticks or integrated gait, not input lock |
| Strafe/backpedal | aim direction maintained, feet follow ground travel | Walk blend while aiming |
| Dodge | takeoff, push, compressed landing | explicit gameplay timeline; finish/interrupt same tick |
| Light attack | windup, arc/contact, release/end | starts from intent; authoritative active frames |
| Cast (windup/release/recover) | clear hand/lantern tell, projectile socket and flourish | cancel only before/after committed phase; no double release |
| Gather/interact | reach/kneel or read, 0.3–0.7s | range validation; item granted on event, not pose |
| Hit/stagger | short upper-body or full-body response depending strength | caps on interruption; no repeated damage loops |
| Death | readable collapse and persistent end pose | terminal state until checkpoint/reset |

- Begin with 1 rig, 1 weapon socket, 1 lantern; 8–10 distinct clips plus variations. Each source clip includes duration, loop, stance, root policy, contact phase, weapon/hand sockets and timeline markers; animation assets can be adjusted without changing authoritative gameplay boundaries. Set character proportions and gameplay height once. Keep clips retargetable for NPCs/one enemy.
- Animation sampling and crossfades at render time; gameplay clocks in integer ticks. Footstep and cast events derive from deterministic contact markers on sim or a documented shared phase. No audio footsteps if a foot never contacts. Adjust stride phase to actual travelled distance; lock supporting foot; use pelvis height and 2-bone IK on uneven ground. Avoid visual foot/knee popping at transitions. For small on-screen characters, good silhouette and gait beat facial micro-detail.
- Aim via upper body masked rotation within believable range, turn entire body when required and preserve legs. Lantern/scarf secondary motion follows damped spring with bounded angles; no expensive cloth simulation initially. Attach prop transforms to hand/hip/back sockets. Optional hands IK for two-handed equipment; first milestone one staff/tool.
- 30/60/120 fps captures: front/back/side/diagonal, walk → dodge → cast, hit during recover, movement while aiming. Review pose sheets and rendered contact events. For procedural art, [character sheet/film tooling](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/docs/CHARACTERS.md) provides source-level inspection. For sprite fallback assert frame counts, uniform atlas cells, shared feet pivots, transparency, no clipping, all facing directions. Do not use AI generated frame-to-frame drift as animation.
- Enemy needs readable silhouette, windup and death first: thin skeletal guardian with large deliberate attack, small pouncing burrow creature, later spore caster. Reuse skeletons where reasonable, but animations and telegraphs must distinguish roles. No unique 3D model for each procedurally generated enemy variant.

**Acceptance:** feet stay on ground and movement/cast looks coherent at game distance, no obvious skating or pose snapping during transitions, contact matches hit and footstep within one tick; same hero silhouette in village and dungeon; physical collisions agree with what the player sees. Record actual gameplay, not just model turntables.

## 5. Real-time combat and game feel

### Control map, v1
| Input | Action | Reason |
|---|---|---|
| WASD / arrows | Move relative to screen | Natural 8-direction travel |
| Pointer | Aim on terrain | Separate aim from locomotion |
| LMB | Basic staff/melee strike or short-range bolt | Reliable attack that doesn't require rare materials |
| RMB | Equipped spell | Distinct crafted magic |
| Space | Dodge | Can react immediately to telegraph |
| Shift | Sprint | Travel and resource commitment |
| E | Interact / gather / conversation | Single contextual prompt |
| 1–4 | Select spell slot | Fast access, no radial menu requirement |
| Tab | Inventory / spellbook | Pause offline expedition by design |
| Esc | Pause / settings | Clear escape path |
| Pad/touch | Later, same intents | Not new combat rules |

If pointer mode isn't available, aim by last direction and soft target assist only within valid cone/LOS. Default avoid auto-aim that selects off-screen enemies. Rebindable keyboard controls. Don't use Ctrl/Command browser shortcuts. Input should establish attack intent at earliest valid tick, not after a timer.

### Timeline is the gameplay, not visual effects
Each move definition: stable action id, cost, cooldown, damage/effect recipe, facing lock or turn rate, allowed move speed fraction, startup ticks, active tick interval or single release marker, recovery ticks, allowed interrupts, reach and shape, targeting mask, clip, FX and SFX IDs. Actor runtime keeps action instance ID, local tick, targets hit set, resource reservation. Sim events reference instance. Distinct requested/accepted/blocked/cancelled/finished is invaluable for debugging.

Initial tuning sheet (60 Hz ticks; not canon/balance yet):
| Action | Startup | Active | Recovery | Behavior |
|---|---:|---:|---:|---|
| Staff light strike | 7 (117ms) | 3 (50ms) | 12 (200ms) | 1.3m arc, ~90°, 10 damage, slight stagger, no full locomotion lock |
| Cinder bolt | 12 | Release at tick 12 | 15 | 6m/s swept missile, 5m range, 6 focus, local burn; hit wall or target, no through-wall |
| Frost ward | 18 | Spawn once | 16 | 8 focus, 1.5m boundary, solid or slowdown only where validated |
| Dodge | 2 | 12 | 10 | 2m travel, mid-window frames 4–10 invulnerable, 15 stamina |
| Guardian slash | 36 | 6 | 32 | 0.6s readable windup, 1.8m arc, 20 damage; backstep or dodge |
| Burrower pounce | 24 | 12 | 25 | direction telegraphed, no homing after commit, landing recovery |

Use integer ticks in data, not magic delays in animation code. Derive presentation timing from data. Tune attack rates through tests and real fights; not balance targets. Enemies don't all attack at once; reserve encounter attack slots, one major telegraph at a time in first room. Resolve death once, never let dead entities continue actions. Player movement axes are independent of facing until an action intentionally limits them.

### Damage/collision correctness
- Distinguish **body** collider, **hurtbox** (what can be damaged), **hit shape** (active attack arc/segment/capsule), **trigger** (interact/pickup) and **environment**. Use layer/filter and stable target id. Body shapes don't take damage automatically.
- Tick test: evaluate attack/sweep at start/end pose, collect eligible hits sorted by stable ID or time-of-impact, check LOS/occluders/faction/iframes, apply exactly once per target per attack instance (projectile consumed unless explicitly piercing), emit HitConfirmed. For fast missiles use swept sphere/raycast segment from previous to new position and earliest actual collider; tie-break deterministically. Cooldown/status expiry integer ticks. Test no clip tunneling even at artificially high projectile speed.
- Melee shape can initially be simple 2D sector in ground plane with radius/angle and wall segment, not mesh collision. Base pose and hit geometry shown in debug. If use animated blade trail, compute authoritative sweep from validated socket data or match authored attack geometry; don't let cosmetic trail hit.
- Player resource spend atomic at commit/release; if cancel before commit, release reservation without duplicated refund; after release no refund. Denied action shows concise reason. Failed placement of ward cannot consume resources invisibly. Separate learned spells from currently equipped slots and finite materials.
- Damage formula start simple: integer base × bounded elemental modifier − armor with min 0; explicit statuses (burn, slowed, stagger) with stack cap, tick interval, expiry and owner. Resistance difference shown in readable effect, no random crits or 40 stat affixes yet.
- World interactions: Cinder can ignite dry web/grass only when tagged combustible; wet state can counter burn; Frost slows creature, freezes shallow marked water path; spores distract or heal depending form; shadow reduces visibility/reveals obscured glyphs later. Treat them as reusable rules on material/state, not handcrafted exceptions per quest. Limit chain reactions and recursion per tick; show source of harm.
- Enemy state machine: patrol/idle → notice via radius+LOS → approach through nav → anticipate (flash/sound/pose, fix aim near commit) → attack → recover → repeat/retreat → dead. Use deterministic local steering with a small number of path requests scheduled (e.g. 5–10 Hz only when target moves or path invalid), active room only. [nav Mesh/Crowd](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/nav/README.md) supports physics-compatible paths and doors. Use its reachability for generation sanity. Don't build behavior-tree editor or runtime LLM. Small explicit state machine before adopting complex behavior trees.
- Line-of-sight and target indicators respect real geometry. Enemy attack rings/lines must match damage shape, respect colorblind readability, never rely solely on red/green. Many attacks telegraph through pose plus ground decal. Safe room and menus pause threats; doorway transition clears stale projectiles/queued actions.

### Impact recipe
The difference between a weak and satisfying hit is timing and contrast, not thousands of particles. On **HitConfirmed** only:
1. Contact pose or physical stagger; tiny 1–2 frame impact freeze of relevant actor/presentation at 60Hz, not queued input loss. Large hits up to 3–5 frames max; choose local hitstop so other enemies don't gain unfair timing. If using [logic.HitStop/Strike](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/logic/README.md), validate sim/action clocks intentionally. Default no global time-slow for ordinary hits.
2. Short sharp flash 40–80ms and high-contrast impact glyph/sparks at contact normal. Particle tails decelerate and fade over ~0.2–0.45s, not huge bloom.
3. Distinct layered original transient and body/impact SFX (stone vs flesh vs metal vs magic); volume/headroom controlled, no constant repetitive high pitch sound.
4. Small compression/recoil and enemy displacement only if physical state permits. Camera kick only for heavyweight hit, max a few screen pixels, optionally disabled.
5. Clear health/status result, minimal number optional, damage read through feedback. Don't show hit feedback on miss; blocked hit gets different shield/glancing cue. No per-frame sound trigger.

**Fight test:** one practice dummy, one guardian, one obstacle, one safe route. Test repeated click under load, hits near walls, invulnerability expiry, action cancel, buffer priority, simultaneous death, damage exactly once, attacks on cooldown, enemy approach while player stands still, projectiles through door transition prevention. Record a clean manual 20-second fight and get a new player to avoid the first slash without instruction before adding another enemy.

## 6. The visual world: cel-shaded 2.5D, not a board

### Art direction / reference targets
Stylised camera distance of an isometric action RPG, clear silhouettes and palette of a painted anime environment. Study [Dungeons of Hinterberg's official press materials](https://www.dungeonsofhinterberg.com/press/) for village/dungeon contrast, [Curse of the Dead Gods](https://store.steampowered.com/app/1123770/) for legible silhouette/light, and [Ravenswatch](https://store.steampowered.com/app/2071280/) for action readability; references only, no copying geometry, textures, characters, names, music, animations, or UI. Create original material and assets after jam start.

| Visual token | Village | Crypt |
|---|---|---|
| Main atmosphere | peaceful refuge, soft moss, cool twilight, warm hearth | deep teal/blue-grey, layered stone, sparse cold light |
| Ground | irregular worn cobbles, dirt rims, grass clumps, gentle level changes | cracked slate, moss, water, engraved floor clusters |
| Light | amber window/lantern, subtle sunlight/cloud shade | isolated warm torches + blue-green bioluminescence |
| Silhouette | crooked timber, roof overhangs, varied foliage, hanging cloth and signs | broken pillars, arches, ribbed vaults, ruins, roots |
| Magic | warm orange cinder / turquoise frost / pale green spore; distinct shape codes | same element language; stronger contrast to dark ground |
| Line/shade | warm dark outline, 2–3 light bands, restrained ambient texture | colored shadows, fewer black edges, no visual soup |

Aim for rich but organized scene, not realistic detail painting. Continuous terrain with irregular paths, angled roof, varying heights, depth and foreground silhouettes. Ground modular grid is internal only; hide outlines/checkerboard. Build paths from curved segments or modular irregular pieces with grass/stones blending seams. Distinguish walkable lane and clutter, sparse decorative interactable props. Character should be big enough to read (target ~7–10% of viewport height at 1080p depending camera); no tiny pawn or camera glued to feet.

### Production renderer qualification
Use [gfx](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/gfx/README.md) shared forward HDR/depth/shadow pipeline, [geo/scene/kit](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/scene/README.md) asset and scene management, [mat](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/mat/README.md) textures/material recipes/custom WGSL. [seq.Rig](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/seq/README.md) documents iso and orthographic wide camera. Validate camera pitch, ray transform and follow in a prototype. No GPU fullscreen copy of a Canvas board in production.

- Start render experiment with one hero, two stone meshes (smooth vs hard normals), one foliage/wood mesh, water and a torch. Compare standard material to two/three tone diffuse bands (e.g. thresholds around 0.35 and 0.7 with small smoothstep width, art directed ambient floor, specular highlight controlled). Keep natural material colors and shadow direction, evaluate under daylight and dungeon lamps. Don't quantize the entire final image indiscriminately.
- Important upstream caveat: mat custom surface shader is documented through mat.Painter and Look, while gfx.Batch supports baked maps and skinned geometry but **doesn't expose all custom shader/layer features via the same convenience path**. Prove an actual skinned hero under intended shader: investigate stable gfx extension path and shared lighting; otherwise use painted material/baked bands with modest screen outline first. Never promise a one-line shader automatically affects every character. Prefer smallest engine extension over a second renderer.
- Outline plan: optional thin inverted hull or depth/normal/object-ID screen edge where available. Scale with screen resolution ~1–2 px, accent dark warm colors on hero/foreground, remove distant noisy edges. Use depth discontinuity rather than luminance-only edges (avoid outlining stone grain and shadows). Test at 720p and 1080p, resize, MSAA, silhouette intersections and transparent spell effects. Don't outline UI. If tooling cannot expose buffers reliably, prioritize readable materials and silhouette over outlines.
- Main passes: shadow views; opaque world/hero depth; optional screen material/depth/normal edge; transparent VFX/water/sprites in documented pass order; post grade/bloom/noise only if justified; HUD drawn last, sharp. Check actual pass compatibility; no handwaving that every effect works atop Kit. Maintain render captures with pass timings and material IDs.
- Occlusion: cut roof over player/room via depth/LOS against collider, fade only occluding visual mesh via stable hysteresis; near wall height cut or fade to ~25–40%, hide ceiling permanently in dungeon view. Don't fade opponent hit indicators. Avoid seeing behind undiscovered room; doors dynamically reveal. Preserve collision when roof fades. Favor authored cutaway walls and roofs rather than expensive per-pixel solutions for jam.
- Light/fog: static daylight/environment, contact/ambient shadow, 1 dominant sun and selected nearby torch lights, shadow only hero/large foreground occluders. Upstream gfx supports more lights than we need; budget not maximum. First test 2 shadow lights and <=8 dynamic visible lights, check real frame times. Fog of war remembers discovered rooms but silhouettes hostile hidden targets only when LOS permits. Atmosphere decorative fog and game darkness are separate; don't make critical hazards invisible.
- Water: stylised narrow highlight and simple scrolling pattern, foam edge where ground meets water; volume/debris no reflection system needed. Ice transition changes texture/color and collision only from sim state. Grass idle wind and cloth gentle noise anchored at base. Torch: emissive core, smooth flicker, tiny smoke/sparks pooled. Dark areas are readable even at brightness slider default.
- [Inkling shader research](https://huggingface.co/blog/harness-hub/inkling-2-mini-shaders) is useful for code-generation iterations of shader math, not a runtime dependency or magic style-transfer solution. Its examples target GLSL; Bones custom material/screen shaders use WGSL. Re-express math, compile, check output frames and performance; don't copy shader syntax directly into a different pipeline. Keep source prompts/versions for original generated materials.

### Environment and asset pipeline
**First scene:** authored village lane with center glowing ward, cottage, forge, herbal workshop, bridge, crypt entrance and edge-of-frame background. Continuous ground from actual meshes with collision, no isolated square. Zero busy overhead labels. Hero leaves an off-screen village path into the crypt entrance; camera bounds and level reveal preserve the impression of a world. **First crypt:** 2–3 chambers, cracked arch, pillars, shallow blue pool, roots, keeper enemy, one gate; diagonal occlusion test; unambiguous exit.

| Asset family | Phase 1 set | Reuse |
|---|---|---|
| Architecture | 2 house silhouettes, 1 forge, gate, 2 arch pieces, beams, fence | rotate only if light/material still consistent, recolor limited palette |
| Terrain | continuous meadow/rock mesh, path segments, rocky border, staircase, crypt wall/floor set | seeded controlled variation, collision proxy separately |
| Clutter | ~6 plants/trees, crates/barrel, lantern, bench, rubble, roots | instancing/placement masks |
| Characters | 1 hero + 1 enemy; keeper variant of rig | distinct silhouette and animation for every role |
| Magic | 5 VFX recipes plus materials (cinder, frost, ward, hit, pickup) | parametrized by element/size/timing |
| UI | icon set for health/focus/stamina, essence/form/modifier, interact, inventory | cohesive line weight and glyph family |

Prefer procedural text assets via Bones model/scene/foliage/character/asset tools when aesthetically adequate; complementary original GLB models for hero and hero-facing props, hand-designed textures/decals. Image generation only for original concept, texture sheets or controlled atlas; not full static screenshots masquerading as game art. Source-of-truth includes source recipes, editable originals, source geometry/rigs, generated runtime assets with manifest.

- Authoring scale: metres, origin at feet/contact point, +Y up, forward -Z; named pivot/socket. Validate normals, winding, material IDs, texture alpha, UV seams, skin weights, bbox, collision proxy. Packing must reproduce texture/animation content. Name content stable `village/lantern_a`, not arbitrary file path-dependent ids. Each asset carries author, creation date, generation source/tool/prompt, license, derived-from, runtime hash, triangle/texture counts. No third-party copied game art. Repo GPL-3.0; preserve Bones MIT notices and all compatible dependency notices. If using community asset donors, check exact license and output rights first; don't assume "open" means redistributable.
- [asset.Store](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/asset/README.md) loads asynchronously, packs by content hash, tracks budget. Use pack only at shipping; loose for iteration. Preload critical hero, room and materials; optional decorations after. If pack reader excludes asset decoder due to build-time discovery, ensure actual assets and readers included, smoke-test release from clean browser/cache.
- Starting budgets (measure on real Mac, adjust): hero 8–30k triangles, enemies 3–15k, props 100–2k each, material maps generally 256–1024, no 4K textures without visible benefit; <=150k visible triangles and <=150 draw calls as an initial goal, use shared/instanced mesh/material where possible. Upstream supports painted figures of ~45k triangles; if look demands such a hero, test cost with two enemies before reducing. Budgets are goals not measured performance.
- Maintain approved style board and reusable material library; consistent shadows, contrast and scale. Render contact sheet in lit village + dark crypt at intended camera. Reject visually incompatible assets even if isolated renders look excellent. Stop adding decorative variants before playable loop is polished.

## 7. Effects and audio

Use [Bones vfx](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/vfx/README.md) data recipes for procedural GPU particles/decal/mesh layers; browser WebGPU compute route. The upstream review/film/describe tools can generate and inspect contact sheets; choose small effects and check actual gameplay visibility. Use generated original Bloodshot effects offline if higher-quality shader/atlas is beneficial. No need to bring in a new runtime renderer. Keep gameplay data separate from particle compute. No VFX should determine exact hit result.

| Event | Shape / palette / dynamics | Audio cue |
|---|---|---|
| Start cast | tight ring or short rune orbit at hand, energy gathers 0.15–0.30s | soft charge rising |
| Release cinder | bright warm leading core, thin tapering trail, 3–6 embers | short dry whoosh |
| Cinder contact | directional flare + 6–12 sparks, brief tiny smoke | impact crackle/body |
| Frost ward | angular icy arc, breath-like vapor, sharp edges; restrained glow | glassy fizz + thin chime |
| Dodge | distinct grounded dust arc, short fabric motion | breath/swish |
| Enemy danger | shape-matched thin telegraph + pose; no strobe | quiet low tell |
| Hit/block | contact flash/angular tick or shield ring; color + sound differentiated | sharp thud / metallic tap |
| Resource pickup | tiny sparkle travelling to hero/brief HUD update | gentle tactile pick |
| Craft learned | three glyphs align/snap into original seal, small burst, no modal interruption outside book | original crisp confirmation |
| Ambient | tiny lantern embers, drifting motes, water ripples, insects/foliage | spatial ambience, footsteps, creaks |

Particle lifetimes vary 0.1–0.7s for combat, long ambience subtle; pool and cap total visible particles (start 500–1000), limit emission per event/tick/region; never allocate thousands on every hit. Use additive blending only on core, alpha-premultiplied trails where supported, coherent normals/local vs world coordinate. Provide quality tiers (half particles/disable expensive distortion and secondary shadows before resolution drops). No unnecessary noise grain, excessive camera shake, bright screen flashes, fake blood gore, or UI motion while aiming. Disable or reduce screen shake/flashing/particle density settings.

Audio: source original satisfying SFX by event and surface (cloth, stone, grass, water), 3–5 variations for repeated footsteps. [Bones mixer](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/mixer/README.md) documents world placement, attenuation, material footsteps, reverb zones, buses and recipes, and is a candidate; [Blood Sound](https://github.com/anomalyco/blood-sound) is another offline procedural source. Audition first, previous synthesized electronic music/voices weren't suitable. Prefer no voices to robotic speech, use written dialogue; original ambient/SFX complete the feel, music only if quality high. Music/sfx/UI master sliders, headroom and per-source voice limits, browser audio starting only after explicit player gesture. For any music use original composition/licensed sources; no protected game melodies. Ship compact audio where supported, validate decode. Mute in inactive tabs. Test repeated attacks under simultaneous enemies and make sure all game state remains correct when audio unavailable or disabled.

## 8. Magic, survival and crafting: the game within the game

### A spell grammar (not a random loot tree)
Separate **discovery** (permanent knowledge of properties) from **crafting** (ingredients consumed to inscribe an equipped spell or reusable catalyst) and **casting** (focus/stamina resource restored according to rules). The player understands what they did, why it worked, and what changed, but can discover new combinations by experimentation.

- Essence defines effect family (Cinder/fire, Rime/frost, Spore/growth), form changes delivery (Bolt, Ward, Aura), modifier changes behavior (Linger, Spread, Chain later). One optional modifier. Initial allowed recipe table curated, not every cross-product. Each ingredient has tags, quantity, source, known traits, and alternative uses. E.g. emberroot usable for lantern fuel, warmed food, or Cinder inscription; scarcity creates choice. Very small recipe pool first.
- **First 6 recipes:** Cinder Bolt (ignite combustible objects and burn foe); Cinder Ward (short-lived boundary catches dry vines); Frost Bolt (slows target; extinguish flame); Frost Ward (freeze marked shallow water into temporary traversable ice or slow boundary); Spore Aura (regen at cost of visibility/aggressive creature attraction); Linger Cinder Ward (longer persistence but extra catalyst). Do not release every recipe if environmental interactions aren't robust. Could start with only Cinder Bolt and Frost Ward for vertical slice.
- Observation teaches material property: cut root, see enemy vulnerable/wet, read glyph, talk to NPC. Journal records known/unseen properties and hints. Every recipe introduced needs at least two useful applications (combat + world interaction) and clear feedback. No giant generic 50-node skill map.
- Magic builder displays known ingredients/forms and slots as legible symbols + plain effect description, focus cost, range, duration. Drag optional, mouse/keyboard selecting supported, preview valid/incompatible effects. Commit atomically, inventory not deducted on invalid combo; craft preview doesn't leak undiscovered lore. A crafted spell goes into chosen slot with clear replacement behavior. Crafting available at village station and one rare dungeon shrine; test full inventory, invalid recipe, duplicate resource pickup, cancel.
- Resource design: health, focus, stamina; light/supplies as one shared expedition risk rather than multiple constant drain bars. First MVP lantern has limited charge replenished from supplies, darkness changes discovery/risk but doesn't softlock the run. Food/healing, three crafting resource categories, small inventory (e.g. 12 slots, capped stacks). Always a valid exit and baseline attack; no starvation meter that forces tedious farming.
- Death: lose expedition-carried materials and temporary discoveries depending tuning, retain learned spell knowledge/ward checkpoint. Restore at refuge with basic supplies so no death spiral. Explicit checkpoint structure; optional seed reroll. For jam, one clear loss policy, no complicated corpse retrieval.
- Return: village ward visibly improves after progress (lights, props, NPC greeting). Spend resources on craft vs upgrade, permanent knowledge and unlock one access barrier. Keep 1–2 meaningful stations first: workshop for equipment/crafting and hearth for healing/ward. No spreadsheet economy.
- Content schema and tests: stable ItemDef, TraitDef, EssenceDef, FormDef, ModifierDef, RecipeDef, SpellDef/instance + ActionDef; quantities in transactions, deterministic seeded loot table with minimum guaranteed essential materials, no inventory changes from renderer. Versioned content validation rejects unknown IDs, duplicate IDs, negative costs, unsupported combos. Save uses stable IDs and version migration.

The distinction from a PoE clone is that knowledge and environment are the loot, not endless item affixes. Give the player a real reason to inspect the world, experiment and return.

## 9. Procedural worlds with authored quality

**Do not generate everything yet.** Fixed camera, visual quality, movement and first combat room need to become coherent before procedural scaling. Use authored room templates and seeded choices, not unstructured noise over a checkerboard.

### Room graph
- Authored sanctuary level persists across runs. Dungeon expedition recipe declares region palette/light, expected length, mandatory discoveries, weighted room roles, optional treasure branch, danger/resource budget and exit. Build abstract graph first: entrance → combat/learning/gather → junction (optional branch) → shrine/craft → gate/guardian → exit/return. Optional alternate route; camp/rest or retreat. Only then choose compatible room templates/door sockets.
- [Bones dungeon](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/dungeon/README.md) already makes 3D rooms, corridors, locks, stairs, props and collision/nav shape. Its solver/check and role/planning capabilities are good structural donors; 2D gen is separate. Test exported crypt in fixed high-angle view, because ceilings/multi-storey and clutter may occlude. Jam starts one floor and cutaway rooms; retain structure but replace bland material/prop choices. Dungeon engine's connectivity doesn't guarantee gameplay recipe availability or traversability of custom assets, so add No Origin-specific validation.
- Each template metadata: id, region, compatible sockets (position, width, facing, tags), bounds, collision/nav proxy, camera limits/cutaway list, walkable spawn points, enemy slots, encounter role, interactables/resources, props/variation rules. Rotation of mesh/collision/socket must agree. Add generated decorative placements only inside masks; never block routes or cover targets. Reuse 12–16 templates later but require only 3 for MVP.
- Generation sequence: seeded graph, choose template, connect and collision validate, place reserved entrance/exit/required materials/knowledge and locks, validate geometric paths with player capsule/nav, spawn foes and optional loot within budgets, bake/publish rooms. Reject overlaps, inaccessible pickups, circular prerequisites and impossible resource constraints. Reserve a deterministic known-valid replacement layout and log reason if a seed cannot satisfy constraints after bounded retries; don't infinite-loop browser.
- Use BFS reachable graph+inventory/knowledge requirements, then nav check start-to-exit, interactions reachable from approach point, room portals linked both ways. Ensure no lock exists whose key/lesson/needed essence is behind itself; every essential loot at accessible safe position before the encounter it gates. Require path home. Build seed tests 1,000 layouts with deterministic hashes per same seed; simulation replay at least known good seeds and randomized property tests.
- Keep loaded active room plus adjacent connector; preload next, dispose stale meshes, audio loops and particles. Pause transition if not ready with brief intentional fade; UI shows loading only if measurable. Save seed, stable room/instance IDs, opened/visited/chests/defeated state; re-generate structure then apply state delta. Failing load returns to refuge safely and logs version mismatch.
- Fog/reveal per room and LOS within room; minimap reveals visited corridors and exit, no global arrows to every item. Optional seeds/room IDs exposed in developer HUD and replay, hidden from normal player.

## 10. HUD, UX, narrative and accessibility

### No dashboard in gameplay
One full-window game canvas, aspect-responsive. HUD only what matters at that moment: top-left health/focus/stamina compact bars; top-right understated minimap/objective icon; bottom 4 slots with selected spell and cooldown; contextual E near world object; brief pickup/learn message. No permanently visible controls card, quest checklist, seed, tech stack title or debug text. In safe village, soften/hide unnecessary combat HUD.
- Title: NO ORIGIN, Play/Continue, Settings, Credits. Start directly to gameplay within 2 clicks. No loading account or server. Main menu accepts keyboard/action. Pause with resume/settings/leave expedition (explicit, no accidental progress loss).
- Inventory and Spellbook: tabs or simple side panel, pause combat offline; readable high-contrast item identity and count, stable keyboard focus, single primary action. If room is unsafe and design instead doesn't pause, explicitly indicate danger; jam preference pause for accessibility.
- Journal: discovered materials/traits, spells, map/goal. Show optional hints and one meaningful current objective not a wall of instructions. Use concise conversations and original dialogue portraits only if necessary; 1–2 NPCs, 3 small quest beats, one short conclusion. Intro visual rather than text wall; small skippable title transitions.
- Interaction prompts attached spatially but rendered legibly, fade if occluded, resolve fixed target priority and exact range. One current target, no clutter of floating labels. Error feedback says why ("Need one emberroot", "Out of reach", "Blocked by wall") and next action where useful.
- HUD and panels follow clear spacing system 4/8/12/16/24/32px, semantic states (hover/focus/pressed/disabled), type scale body 14–16 at 1080 target, headers 20–24, consistent icon stroke, warm ivory text on deep slate panel, element color paired with symbol; no excess outlines, decoration or redundant labels. Use scalable native engine UI; validate browser legibility at 1280×720 and Mac retina/resized; avoid pointer-only UX.
- Accessibility: rebinding, remapped display labels, pause anytime, subtitles/text, color-independent telegraph shapes, opt-in simplified aim assist, adjustable camera shake/flashes/particles, audio separate buses, minimum contrast/size, no tiny click target. First use tutorial with live action receipts, not "press every key" wall. Test no-mouse flow for navigation/interaction/spell via last aim.
- Onboarding teaches by doing, 3–4 contextual prompts: move, interact, practice action, dodge telegraph. Skip/replay help. Stop input from being applied to game behind menus. Never rely on memory of a tooltip to know item costs or controls.
- Use [Bones ui/Kit](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/kit/README.md) HUD/prompt/widgets, not a separate browser DOM game UI. Allow JS only for platform shell not game rules. Native app/HTML choices share navigation logic.

## 11. Engineering quality and iteration workflow

### Target budgets (aspirational, not existing benchmarks)
| Metric | Early prototype gate | Jam-quality target |
|---|---|---|
| Mac browser frame time | first room stable ~16.7ms average, p95 <25ms on actual hardware | 60fps at 1080p target, p95 <20ms; 30fps quality fallback |
| Simulation | <=3ms/tick typical, <6ms p95 active encounter | budget for 10–16 active foes, no work updating offscreen dungeon |
| Render | no continuous allocations/texture recreate; record CPU/GPU timings where available | render quality adapts (particle/light/shadow then resolution); stable controls regardless of frame rate |
| Initial download | record compressed WASM + asset sizes; low tens of MB rather than huge pack | aim ≤20MB compressed playable core, lazy-load optional content if needed, ≤50MB total target |
| Load | first play on normal local connection <5s after cached runtime; show real progress | first-time typical connection under ~10s subject to asset sizes; no blank frozen tab |
| Memory | record actual CPU/GPU footprint and after room loops | aim <256MB WebAssembly linear memory, <512MB tracked game/browser resources if feasible; no growing leaks |
| Stability | 20 consecutive play/return, resize/blur/restart | sustained one-hour run, replay/saves/upgrade tests; no crashes, unhandled Promise errors or WebGPU validation errors |

Measurements are hardware-dependent. Baseline with physical Mac Chrome (Apple Silicon), native Mac; second browser Safari or Chromium-compatible; real supported Windows baseline before packaging. Software GPU headless tests validate correctness only, not fps; don't claim performance from them. Browser WebGPU requires supported browser/secure context (localhost is appropriate); don't use insecure remote URLs or special user flags. Wild drivers/device loss: pause, recover or offer explicit restart/low fallback without destroying save. Test default single-threaded web build on itch embedding; multi-thread cross-origin isolation may not be allowed so don't rely on SharedArrayBuffer. Gracefully handle audio/browser suspend.
- Repro tools: pin compiler/engine/asset dependency hashes, clean build script, capture exact commands/output, document OS requirements. Track one engine version; update separately with compat and visual tests. Cold/warm build times measured later. No automatic release on every push; docs-only commits do not need expensive build pipelines. Manual validation and opt-in CI for release.
- Asset build: git keep editable original and small generated manifests. Large generated artifacts through reproducible tooling, release attachments, or LFS only if team agrees. Never put credentials/assets from other private projects in public repo. For itch archive, include entrypoint index.html, relative URLs, bundle reachable assets, tested offline/no account, license notices, credits/AI disclosures.
- Debug tools: `tools/bones` [agent guide](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/docs/AGENTS_GUIDE.md) supports deterministic playing, screenshots, model/character/effect review, headless bench and command-line API; choose a test script, record first bad tick, iterate on a single feature. No runtime AI required. Use optional dedicated debug map, scripted input, state dump/hashes and reproducible seed.
- Every vertical slice: implement one observable feature, add pure rules tests, replay actual gameplay entrypoint, capture 2 gameplay frames or ~10s clip at target camera, inspect visuals, profile. Link evidence in project docs, including what isn't verified. No screenshot-only "done" claims. Maintain known-good nightly locally for comparisons; avoid concurrent source changes without explicit branch/worktree ownership.

### Test matrix
| Suite | Required cases |
|---|---|
| Legacy regression | old build remains playable, actual WASM core and browser checks stay green until explicit retirement |
| New sim | stable tick, seed/hash, independent randomness, input edge, pause/focus/reset, invalid command, overrun guard |
| Movement/collision | continuous normalized speed, sweep tunneling, corner slide, NPC separation, step/slope, LOS, collider vs visuals |
| Timeline/combat | costs, one hit per target/instance, dodge iframes, recovery/cooldown/cancel, blocked cast, wall projectile, status expiry, death stops |
| Inventory/recipes | atomic consume/grant, unavailable ingredient, stack limits, duplicate events, no event from draw, deterministic loot |
| Worldgen | ≥1000 graph+geometry seeds, lock/resource feasibility, exit path, no spawn overlap, bounded retry, known seed fixture |
| Save | checksum/version; corruption and interrupted write, round-trip room state, new seed vs continue, death, updated content IDs |
| Web E2E | actual index via localhost and packaged ZIP, load/rebind/resize/blur, pause/resume, whole journey, reload/continue, WebGPU adapter/pipeline errors, input focus, fallback explicitly labeled |
| Visual | same scene/camera and time of day, before/after 1080p, animation eight facing pose sheet, swing collision overlay, light/occlusion/water/weather, HUD pixel sizes, high/low options |
| Human playtest | time to first meaningful action, number of stuck moments, median session length, can identify spell outcomes/telegraph without tutorial, cause of deaths, desire to take another run |

First-time testers should be able to enter crypt, craft and return without developer instructions. Show a clear ending. Ask for observed confusion, record actual run; fix friction instead of adding features.

## 12. Phased roadmap with exit gates

Phases are ordered by **dependency and visible quality**, not broad parallel tech projects. A team of 2–3 can split the art pipeline, gameplay feel and content only after agreeing the coordinate/ID/action contracts. Every milestone has a playable build. Estimate is a timebox, not guaranteed hours. Release cadence: manual snapshot at meaningful milestones, no release while unfinished.

| Milestone | Time box from Jan 2 | Deliverable and decision gate |
|---|---|---|
| M0 ENGINE & ROOM | Jan 2–4 | Pins/build, real Mac WebGPU, production package, 3D scene and depth/camera, legacy demo stays. Evidence: actual game screenshot, movement input test, reproducible build. |
| M1 FEEL LAB | Jan 4–6 | One controllable hero, 8-way movement/dodge, collision, fixed-angle camera, 4–6 smooth animated states, one target dummy. Visual benchmark at real camera, no village polish yet. |
| M2 VERTICAL SLICE | Jan 6–10 | Original cel-shaded village lane + one crypt, light/materials/occlusion, one enemy with telegraph + combat/VFX/SFX, two recipes, gather and return to restore ward. First full 5–8 min ride. No expansion until this is fun. |
| M3 SYSTEMS & CONTENT | Jan 10–15 | Typed data, craft/journal, focus/stamina/light, save, three enemy roles and controlled procgen (first 6–8 room modules) with connectivity and loot tests. 15–20 minute play. |
| M4 EXPEDITION ARC | Jan 15–21 | 30–45 min authored story/procedural mix, one clear boss, visible refuge consequence, ending/retry, safe checkpoint, low quality mode. Cut features if first-time testers cannot finish. |
| M5 POLISH & QUALIFY | Jan 21–26 | Controls/visual/audio pass, difficulty accessibility, fresh testers, actual Mac+browser device timings, Windows build if feasible, packaged itch local test, source/license records, bug freeze. |
| RELEASE | Jan 26–29 | Final test, 60s+ original trailer incl uninterrupted 30s gameplay if required, free browser deployment/upload and submission checklist. Target complete by Jan 27 to leave deadline buffer; confirm final rules before submission. |

Jam dates based on [official site](https://joinaigamejam.com/#/schedule) and earlier rule review: deadline 29 January 2027 4:59pm AEDT. [Official rules](https://joinaigamejam.com/#/rules) / [FAQ](https://joinaigamejam.com/#/faq) can change: verify current duration/platform/trailer/disclosure rules and final exact timezone. Do not reuse old game material unless clearly permitted. This plan **does not** authorize public releases, jam submission, or contacting organizers; those are later owner decisions.

### Agent-ready backlog (do in this order)

| ID | Task | Depends | Acceptance |
|---|---|---|---|
| E01 | Pin Bones, Blood, LLVM; bootstrap + export script | — | fresh checkout builds official starter and No Origin scene |
| E02 | Test actual Mac WebGPU and native, capture real GPU status / errors | E01 | scene loads, draw with depth, keyboard movement, replay; real hardware timing recorded |
| E03 | Define sim interfaces/input/events/content IDs, new independent tests | E01 | fixed tick deterministic fixtures, no gameplay in host/UI |
| E04 | Add iso orthographic camera in real scene | E02 | 50–60° elevated fixed angle follows and maps pointer to ground |
| M01 | Hero controller velocity/accel/sweep and normalized aim | E03,E04 | straight vs diagonal, start/stop/corners/slopes |
| M02 | Dodge, input buffer, focus/transition rules | M01 | test collision+iframe windows, no after-blur movement |
| A01 | Character rig/cast original look, 8 directions test | E02 | portrait + actual gameplay capture, approve path A or B |
| A02 | Locomotion graph and contact events | M01,A01 | walk/run/stop/turn at 30/60/120, no skating |
| A03 | Cast/dodge/strike/hit/death animation and sockets | A02,M02 | matched markers and authoritative action timeline |
| G01 | 1 hero and sample stone/wood/foliage shader look | E02,A01 | show same view in day/dark; compare 2–3 band treatment |
| G02 | Lighting, cutaway roofs, map bounds, haze | E04,G01 | hero visible behind walls, no floating board or seams |
| C01 | Timeline, resource checks, target damage/LOS | M01,E03 | exact hit once, cooldown, no through-wall |
| C02 | Projectile sweep & enemy timing/telegraph | C01,M02 | enemy moves while idle, clear dodge/attack windows |
| F01 | Original hit/cast/ward/dodge/pickup FX & audio | C01,A03,G01 | frame sheets + actual hit/miss results; pooled budget |
| L01 | Hand-authored village and crypt modules | G01,G02,M01 | traversable path, gate/exit, collision/visual agreement |
| L02 | Gather/craft/ward transaction; restore village | C01,L01 | complete new 5–8m loop, no lost/duplicate item |
| U01 | Fullscreen HUD, pause, context prompts, intro help | M01,L02 | no debug dashboard; new player understands loop |
| Q01 | Vertical slice playtest/record/perf | F01,L02,U01,A03 | one real 5–8min play with good movement/visual/combat; fix top 3 issues |
| S01 | Data-driven spellbook/inventory/journal | L02,Q01 | two essence × two form combos + invalid tests; each recipe useful twice |
| S02 | Survival/light + checkpoint/death policy | S01 | clear spend choices; guaranteed baseline recovery |
| P01 | Dungeon graph/template socket generator/solver | L01,Q01 | 1000 seeds pass connectivity, locks, material and exit constraints |
| P02 | Runtime room transitions/nav/save state deltas | P01,E03 | no stale actions, no leaks; continue exact room |
| C03 | Two additional enemy types and mini-boss | C02,Q01 | distinct visual tell/role; no enemy spam |
| N01 | Narrative and village NPCs, final ward + boss | S02,C03,P02 | beginning/middle/end; original authored story |
| U02 | Accessibility/rebinding/quality/settings | U01,Q01 | no mouse-only dead ends, dim/shake options and real quality capture |
| T01 | Full campaign replay + independent playtest | N01,U02 | first-time 30+ minute finish without developer help |
| T02 | Release QA, web ZIP, credits, trailer | T01 | clean packaged browser run, no account/ML, licenses and final rule audit |

### M0 first work session — choose the smallest task that changes the look
1. E01+E02: lock engine and build new No Origin package, verify real Mac WebGPU.
2. E04+M01: hero with continuous movement and camera on a single terrain test area.
3. A01+G01: compare actual game frames of original hero and a material under the fixed camera; settle visual path with owner.
4. Next M02/A02/C01, then one real room. If a shader/hero issue takes time, report precise missing engine capability and a viable alternative.
5. No procedural content, new narrative scope or public release until M0/M1 accepted.

### Beyond jam: extensibility opportunities (not required yet)
Additional biomes, layered map depths, discovered semantic spells, richer reagent interactions, equipment slots/enchantments, village rebuild/quest branches, narrative scenes, optional hand-crafted challenge realms, boss patterns, controller/mobile, modding, seed sharing, richer physics/terrain, audio/music. Add only where core is stable and players actually use it. Do not build global crafting economy, infinite worlds, conversation model, multiplayer, procedural animation editor, voxel terrain or proprietary custom engine before simple combat and village feel excellent.

## 13. Sources to keep open during implementation
All engine references below are pinned to the version used for qualification; read the actual API source and tests before borrowing features. The list is a starting point, not a claim all capabilities are integrated.

- [Bones v0.11.0 source](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0), [starter third](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/games/start_third), [starter rogue](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/games/start_rogue), [web build script](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/tools/build-web.sh), [engine limitations and setup](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/README.md).
- [Kit](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/kit/README.md), [physics](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/phys/README.md), [nav](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/nav/README.md), [logic](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/logic/README.md), [input](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/input/README.md), [camera](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/seq/README.md).
- [Animation](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/anim/README.md), [cast](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/cast/README.md), [character guide](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/docs/CHARACTERS.md), [gltf](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/gltf/README.md), [standee](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/standee/README.md).
- [Renderer](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/gfx/README.md), [materials](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/mat/README.md), [VFX](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/vfx/README.md), [mixer](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/mixer/README.md), [dungeon](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/dungeon/README.md), [asset loading](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/engine/asset/README.md).
- [Blood upstream](https://github.com/anomalyco/blood), [Bloodshot](https://github.com/anomalyco/bloodshot), [Blood Sound](https://github.com/anomalyco/blood-sound), [Inkling shader article](https://huggingface.co/blog/harness-hub/inkling-2-mini-shaders).
- [Bones agent workflow](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/docs/AGENTS_GUIDE.md), [upstream performance caveats](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/docs/PERFORMANCE.md), [official jam](https://joinaigamejam.com/).

**Definition of playable quality:** someone who has never seen the original tech demo can launch No Origin in a browser, intuitively walk and fight in an illustrated world, discover and combine magic, choose how to use finite supplies, return to a refuge that visibly changes, and finish a memorable story. Every milestone should move measurably toward that goal.
