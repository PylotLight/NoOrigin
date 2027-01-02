# No Origin — gameplay and production roadmap

**Active implementation plan · 2 January 2027.** A browser-first Blood-native 2.5D dark-fantasy action/survival RPG. Study the world, learn its lost words, craft and use magic, venture into dangerous ruins, spend limited resources wisely and return to a village whose people live their own lives. Original cel-shaded/anime-influenced art, real terrain, real-time action, offline, no runtime LLM. Target a complete, replayable 20–25 minute first story run (at least 15 minutes of genuine gameplay under the currently reported jam rule); expandable after that.

This is the active game-wide ordering, mechanics specification and acceptance contract. Domain details: [CONTENT](CONTENT.md), [STORY](STORY.md), [WORLD](WORLD.md), [approved names](WORLD_NAMES.md), [intro](PLAYABLE_INTRO_ROADMAP.md), [ART BIBLE](ART_BIBLE.md), [quality audit](GAME_QUALITY_AUDIT.md), [surface](VILLAGE_SURFACE.md), [traversal](TERRAIN_TRAVERSAL.md), [residents](ORRAVEL_RESIDENTS.md), [title](TITLE_SCENE.md), [lighting](NIGHT_LIGHTING.md), [contact](CONTACT_FEEL.md). [Earlier engine plan](archive/ROADMAP_ENGINE_PLAN.md) retained as historical technical reference; superseded controls, schedule and status are not requirements.

## 0. Current foundation and pillars

Legacy core/web is the old Ember Debt board fixture, not the product. Production is game/ using pinned Bones v0.11.0, Blood 0.0.28 and real 3D geometry with 2.5D framing, native/WebGPU. Do not migrate again.

| System | Real implementation or authored data | Completion gap |
|---|---|---|
| Engine | Native and WebGPU export; opening PR baseline 143 tests, 108 recipes; actual native replays and software-render captures | Mac Metal/browser hardware play and profiling; packaging |
| World | Live isolated title; Orravel village, Vessan woodland, Nereth cave; actual 625-frame enter/return replay. Elevated terrain update rises 6.475m with physical cliffs, steps and crates | real physical exits between all dungeon rooms, quest-linked changes, save deltas |
| Movement | Original skinned Ash, continuous 8-way, seven weapon poses, dodge/guard, cloth, camera tuning, directional contacts. New terrain-aware sole IK, step, bounded Q mantle/descent | target-device visual polish, traversal robustness and additional ladder/vault affordances |
| Residents | Original Maren/Pell rigs; deterministic local schedules, navigation/capsules, actions and branching dialogue vertical slice; Cantor remains dungeon character | systemic jobs/needs/social reactions and persistent quest facts; more residents |
| Combat | Court goblin, melee timelines, hover/aim, stance, hitstop, reactive VFX/SFX and wall checks | authoritative player health/status/death, crypt creature AI, actual projectile sweeps, loot/boss |
| Magic | 4 essences, 4 forms, 3 modifiers, 12 authored spells/recipes, 13 reactions, grimoire/journal, focus + reagent spend, one real ice collider and thaw | discovery/station-gated craft choices, finite resources and spatial effects, real ward progression |
| Economy | 12 slots/capped stacks, atomic pack transactions, deterministic loot and graph variants, lantern depth drains | inventory UI, node harvest/regrowth, gear/forge/trade and death policy wired into game |
| Narrative | Auvren atlas, four quest beats, 7 room scenes, 3 routes, lore/knowledge; actual start and return | production quest/door/encounter/ending wiring; not a completed campaign |
| Graphics/audio | Original assets, custom cel shader, night-light correction, live torch/Cinder effects, 86 original spatial audio clips, quality control | real Mac visual/performance gate, genuine renewed GI/occlusion and audio playtest |

**Design pillars:** (1) knowledge is progression; every learned word has a combat or world use; (2) materials shared between spells, food, light, forge and ward create choices; (3) reactive but committed action, terrain that matters; (4) living inhabitants with goals and memories, rather than static quest signs; (5) compelling illustrated dark fantasy with readable silhouettes; (6) small interconnected systems and measurable playable milestones, not feature quantity. Keep all generated/edited assets original, licensed and reproducible.

## 1. Player experience: full first run

The Holding is a language of physical rules; the Slipping is the loss of held meaning. The Courier's forgotten origin and lantern provide mystery. The village is the emotional stake rather than a menu between runs. Teach by doing, not a long explanation.

**Loop:** Orravel refuge → talk/observe → gather/learn → craft/equip/prepare → cross Vessan → enter Nereth → fight and experiment → weigh another room against lantern/supplies → extract/bank/restore → prepare differently → Ossair and homecoming.

| Time target | Journey | Real acceptance |
|---|---|---|
| Title | moving wayside vignette with Begin, Settings; Continue only with a valid save | title cannot spend fuel/quests or fight; clean menu actions |
| 0–5m First Light | Spawn at Orravel; meet Maren/Pell, gather finite emberroot; learn ASH at hearth, cast on cold brazier | beat.first_light once, first meaningful choice <90s, light changes in actual scene; enough stock to both craft and cast |
| 5–10m Quiet Arch | Follow Vessan forest uphill to Nereth; read STILL, experiment with ice/water, fight real guardian, acquire shard and turn back | teach dodge and useful Rime, guaranteed shard, physical return and optional detour |
| 10–12m Refuge | Return shard, discuss discovery, choose oil/broth/gear or another word | beat.quiet_arch once, actual ward stage/light unlock, safe checkpoint |
| 12–18m Deeper expedition | Choose root vault or sunken vestry; harvest/learn, risk lantern, discover shrine | branch choice and real reagent tradeoff; safe voluntary return |
| 18–23m Ossair | Drowned Cantor live encounter with telegraphed verse attacks, counter using known words, take Glyph Seal | real boss defeat and safe exit, beat.drowned_choir once |
| 23–25m Homecoming | Rekindle hearth, residents react, reveal Courier's connection to seal | beat.homecoming once, visible consequence and clear ending/credits/replay |

First finish the coherent First Light → Quiet Arch internal milestone. Then finish the complete campaign. Do not pad gameplay with long empty travel or add multiple biomes before this run is worth playing.

## 2. Engine and development contracts

- Blood .28 / Bones v0.11.0 at commit 06a04713f02b0c316eb19b5cebb0fe0314963ed3. Bun and pinned native SDL/WGPU dependencies; LLVM/LLD 23.1.9 tested for web. tools/court.sh is the actual game entrypoint. Preserve source and GPL-3.0/MIT notices. Offline, no account/server, no parallel runtime renderer.
- Authoritative 60Hz tick: input edge → intents/action timers → physics/nav/entities → exact contact/interactions → spend/grant/reaction/quest transactions → ordered event receipts → interpolation/presentation. UI/draw must never award damage/items.
- Content IDs remain stable as display names change. Auvren = vale, Orravel = village, Vessan = forest hillside, Nereth = cave/dungeon, Ossair = buried sanctuary, Rellun/Serev = future regions. Refer to [WORLD_NAMES](WORLD_NAMES.md). Persist IDs and facts, never GPU/physics handles. Separate seeded topology, loot, AI scheduling and cosmetic RNG. Bound active sim/path requests to loaded scenes.
- Folder ownership: game/content typed authoring defs; game/sim pure transactions/economy/quest/save; game/motion action/locomotion math; game/no_origin runtime Bones integration, UI, actors, and assets; art/tools source and generated assets; tests native replays; docs source of design and actual evidence.
- Surface/room/title transitions bind correct physics, nav, sky, GI, foliage, VFX ground, sound and camera; reset only intended round state, retain pack/facts on travel; pause/settings/focus loss don't advance authoritative state. No stale actions, collider IDs, projectiles or particles across worlds.

## 3. Movement and terrain traversal

Real heightfields and collision, not a flat board with decorative hills. Village has inhabited clearing, slopes and paths; the cave is cut into Vessan's hillside. Match door, lamps, building foundations, pines, NPC anchors and ground to actual elevation. Useful cliffs and terraces, distinct accessible routes and impassable steep walls.

| Feature | Mechanics and player feedback | Test |
|---|---|---|
| Walk/run | 8-way normalized screen-relative movement, pointer/twin-stick aim independent of legs; current walk ≈2, run ≈3.8 m/s; smooth weight transfer and acceleration | equal diagonal speed, stop/turn on slope, no drift or collision tunneling |
| Slopes/steps | native capsule follows physical ground, step ≈.35m, engine max slope ≈49° while authored route gentler; real ground normals drive foot plant | physically ascend 6.475m village→cave and return; .22m practice step, tall wall blocks |
| Mantle/climb | Q deliberate static ledge traversal only with verified face/support/clearance, bounded height and swept capsule path; arms reach/legs tuck, weapon stowed; gravity on refusal | .62m crate climbed/settled, walk off and land on floor; reject higher, narrow, ceiling, airborne and mid-path obstruction |
| Descents/drop | true ground support, step down, controlled fall and landing pose (not snap); later fall damage and last safe position after health implementation | leave crate/drop without floating; foot/contact event corresponds to physics |
| Dodge | Space physical roll, explicit stamina cost, iframes and recovery; no clipping walls or repeated free dodges | collision/iframe/cancel tests, stamina exhausted meaningful |
| Extension | authored climb points, deliberate jump/vault, stairs and ladders, controlled prop push, depth shortcuts | only after validated clearance/support/landing, no climbing arbitrary cliffs or invisible walls |

Current traversal code should use native phys capsule and IK downcasts, not move render mesh separately. Keep body/hands/sockets coordinated with weapon animations. Cameras follow true height, occlusion clearance; cutaway roofs/foreground fade visual only, collisions stay.

## 4. Characters, animation and feel

Original Ash 29-joint humanoid + scarf, separable outfits, Maren/Pell/Cantor named skinned GLBs and compatible rig. Reuse anatomy rigs and named sockets, not identical overall silhouettes. Blender/Baku for authoring, Blood/Bones for runtime animation; preserve editable sources and GLB validators.

- Lower body: distance/velocity gait, start/stop, natural turns and crossover on valid ground, local stride/foot locking, uphill/downhill support, leap/landing. Upper body: look offset, guard stance, timed weapon-specific attacks, spell charge/release/recovery, hit flinch/death, grip on both hands for staff/greatsword. Bow arrow/string and staff cast socket match pose. No uncontrolled root-motion translation.
- Cloth/hair: bounded simulated mantle/scarf and garment layers, pins/capsule collision, nonfinite guards and quality tiers, no cape explosion or clipping; later beautiful face/hair, blinks/expressions and layered garments. Impact presentation local hitstop, directional impulse and optional camera/flash, exact hit vs miss feedback.
- Residents: job-specific work/tend/sweep/repair/inspect, walk/carry/rest, face and greet speaker, react to danger. Action station dictates pose; not a random animation loop.
- Creatures: distinct body scale and silhouette, windup/chase/pounce/stagger/death. Later controlled ragdoll/limb effects if worthwhile, no expensive simulation until genuine visible improvement.
- Acceptance: actual game-camera animation clips at eight headings and different frame rates, boots contact terrain and crate, weapon trail and hit socket align; no authority changes during visual hitstop. Inspect real captured frames, not just a model sheet.

## 5. Combat and AI encounters

Player always has basic melee even without reagents. Action instances have startup/active/recovery, facing constraints, movement fraction, hit shape, target mask, cost, interrupt/cooldown rules, clip and SFX/VFX keys. Authoritative ticks, not animation paint. Distinguish body collider/hurtbox/attack shape/interact triggers; real sweep or sector + wall/LOS, one hit per target/action, status caps/expiry, armor/health; resolve death once. Fast projectiles use swept collision at actual target or wall, not endpoint or room-global hit. Commit resource spends once and precommit interruption doesn't cost reagents.

| Weapon | Distinct feel |
|---|---|
| Staff | two-hand arc/thrust, control, mixed spell/ward posture |
| Shortsword | quick close cuts, combo and short recovery |
| Sword | balanced horizontal/rising return |
| Sword + shield | guard, block stagger, counter, slower approach |
| Greatsword | deliberate two-hand grip, wide heavy impact, longer recovery |
| Bow | aimed draw and release, physical trajectory |
| Wand | precise word release, explicit cast/stamina/focus rules |

Enemy state machine: routine/patrol → notice (LOS/noise/range) → approach via nav → telegraph and lock direction → committed attack → recover → replan/retreat/stagger/death. Bounded path replans, attack slots, no stun-lock or simultaneous unreadable attacks. Four live roles:
- Guardian heavy telegraph (about .6s), guard/recovery, guaranteed shard; first full crypt fight.
- Burrower pounce with clear line, short and interruptible recovery, flanking pressure.
- Sporecaster ranged hazard/zoning, reposition and avoid old hazard; an alternate magic approach.
- Drowned Cantor in Ossair: verse phases, water/ward interactions, counter windows using learned words, recovery supplies, unique seal and safe return.

Defenses: dodge, shield, reposition, ward, use material effects; not DPS-only. Body reactions, hitstop, blood/sparks and sound grounded in actual damage receipts. First stable fight at Nereth before expanding roster; practice court remains dev test. Player health/death must work beyond hit flash.

## 6. Living world, terrain settlements and NPC simulation

The village must feel alive when the player does nothing. Small, deterministic Radiant-style autonomous people; **original** behaviors and dialogue, not copied game content. Native pathfinding/physics instead of authored teleport; no runtime LLM. Use stable character IDs and world facts; actor body created on level load, state independent of body.

| Component | Design |
|---|---|
| Person definition | Role, household/workplace, named station refs, social/faction, persona, priority/need tendencies, inventory/services, routine and dialogue set, rig/outfit |
| World clock | Shared day/night time. Accelerated local 60s day for POC, tunable believable pacing later; title/pause stop; loaded residents genuinely move, offscreen coarse simulation |
| Schedule | Sleep/home → meal/rest → work/maintenance → social/greet/patrol → rest. Maren tends hearth, workshop and home; Pell inspects ward, walks lantern road and rests. Vary by weather, ward stage, events, work hours. |
| Intent and needs | Deterministic priority/utility: active danger or safety > talk/trade > quest/world event > urgent needs > schedule > idle. Hunger/tiredness/social only if useful, bounded goal scoring, don't create gratuitous meters. |
| Movement/stations | Navmesh path with capsule/slope support, occupied seat/bench/forge reservation, bounded repath retry and wait if blocked. No arbitrary straight-line path through wall/teleport on-screen. Rebuild path on loading. |
| Activities | Travel, working/tending/repair/carry, eat/rest, inspect, greet, react, trade. Start/arrive/duration/end; arrival animation distinguishes real action; meaningful world change requires event not arbitrary pose. |
| Social memory | met, heard, relationship/reputation when relevant, chosen response, restored ward/quest facts and rumors; persistent bounded facts. Jobs change when player helps/harms or world becomes dangerous. |
| Dialogue | stable node/speaker/line/choice and conditions; explicit next + effects; back/end, repeat-aware, pack/knowledge conditional, body faces speaker. Open via proximity+LOS, suppress gameplay input, close/cancel reliably. No automatic quest completion from asking a question. |
| Economy/services | Hearthkeeper offers healing/preparation; smith crafts from blueprint, herbalist replenishes stock, apprentice guidance; resident schedules/time and stock visible, don't lock required progress until arbitrary real-time wait. |
| Persistence | world clock, actor facts/routine and meaningful state, reserved station, choices; serialize stable IDs, not nav/physics handles. Preserve on reentry/continue; reset new run. |

First slice: Maren/Pell real schedule, nav and physical body, work/tend/inspect/rest poses, T proximity conversation, branching responses conditioned on actual spells and memories. Extend with blacksmith, herbalist and other original residents, two resident conversations, work station doors/availability, responsive danger and ward events, dynamic jobs and meaningful trades. Save-driven behaviors, related quest facts and visible world changes then form the settlement simulation. **Jam:** two meaningful residents plus core quest chain, 4–6 if time, no full town-economy/crime system. Post-jam: wider routines, household/faction/reputation, jobs/ownership, town growth/trade across Auvren.

Acceptance: both residents follow at least 2 jobs and rest over one accelerated day, terrain/nav collision true; redirected if path blocked and no teleport; player talk pauses safely and returns; real choice branches and persistent fact change, no duplicated quest rewards; new day/return/checkpoint preserve expected state.

## 7. World presentation, VFX and audio

Cel-shaded 2.5D high-quality originals, cool twilight/warm sanctuary and cold wet dungeon. Grounded layered hills/rocks/wood/architecture; believable vegetation, roofs/cutaways and occlusion preserve physics. Correct material maps/UVs/sRGB; material-aware highlights, actual contacts and AO/shadows, real GI only if baked/verified. Dynamic torch and Cinder flame tongues/core, convection-like smoke and embers, icy water/freeze/debris, spore and shadow shapes; charge/release/hit/residue distinct. Use actual game state to spawn bounded VFX and local lights; no giant persistent glow that hides playing field. Revisit night GI on supported Mac, no fabricated BGI. Quality settings reduce lights/shadows/vegetation/particles/scale before sacrificing responsiveness; optional TAA, actual render comparisons with reference.

Original 86 runtime SFX: spatial footsteps by surface, gear/clothing, hit/blocks, release and impacts, pickups/ward and ambience; scoped reverb/crossfade, no duplicated or stale sounds. Validate real device and browser audio gesture. Add original approved village ambient, suspense exploration, combat, boss and homecoming music via state transitions and independent volume. No recognizable protected music melodies or robotic placeholder voice as shipped dialogue.
Bloodshot offline for cinematic shots, original atlas/effect baking and title assets; Bones actual live title and in-engine scenes. Blender/Baku for authoring rigged 3D. Do not substitute concept images for actual game screens. Source provenance, licenses, hashes, geometry budgets.

## 8. Deep magic, crafting, survival and progression

Magic is a craftable language: **discover → learn → inscribe chosen combination at correct station → equip → cast with cost → local physical outcome → journal knowledge and new options**. Existing content/magic, grammar, economy, inventory and balance tables are authoritative for IDs and costs; not a claim all combinations work. 4 essences × 4 forms × 3 modifiers, curated 12 spells/recipes, 12 Holding words, 5 fragments, 8 statuses and 13 actual proposed reactions. Curate around 6 genuinely distinct functional spells for jam, enable additional combos only when their use works.

- **Discover** via real inspection/contact/material or glyph, not auto-learn from unrelated UI. Store discovered trait/word once in notebook.
- **Craft** at hearth/workshop/shrine; explicitly choose known recipe/form/modifier, show missing words/materials and exact cost; no arbitrary K chooses next affordable recipe anywhere. Consume once atomically, invalid denies politely; cannot pay or full pack causes no lost ingredients. Learned spell permanent knowledge, equipment/slots separate, per-cast reagent and focus distinct from inscribe cost.
- **Cast** actual action timeline with spatial projectiles/wards/walls/traps/auras; sample authoritative targeting/LOS at commit. Reagents spend once, invalid placement/precommit cancel refunds reservation. Baseline melee always available.
- **React** locally: material tags/state (dry, damp, frozen, burning, regrowing, held/charged, shrouded) on actual entities/regions; collision & state outcome, bounded chain propagation and expiry; meaningful puzzle consequences. Current room-global reactions still need spatialization. No “all wet ground in room freezes” because any projectile was fired.

| Essence | Example | Two useful real interactions |
|---|---|---|
| Cinder / ASH | Bolt, Ward, Linger/Trap | fire damage, ignite cold hearth/dry web, locally thaw ice |
| Rime / STILL | Bolt, Ward/Wall, Chain | slow/lunge delay, locally freeze shallow crossings or quench flame |
| Spore | Aura/Trap | heal/focus regen or light, distract/alter growth |
| Shadow | Hush/Veil/Bolt | conceal/detection or hold/reveal glyph/seal |

- **Resources**: effective balance focus 30 +2/s, stamina 60 +6/s; lantern 100, oil +25; depth drain 4/8/14 every 10 seconds; armor mitigation integer damage min1. Health goal 100, supplies 12. Existing resource metadata focus40/stamina100 inconsistent with effective balance: reconcile HUD metadata, don't introduce another pool. Dodge/run actual controlled cost, rest/hearth, consumable and lit ward. No tedious passive hunger meter for jam. Darkness reduces lantern/navigational advantage while preserving readable safe escape.
- **Inventory** 12 slots with capped stacks (ordinary 9, oil/consumables 5, unique tools/gear/quest 1); real pickup, merge-first, remainder stays in world, inspect/use/equip/drop/sort/cost. Critical quest items/blueprints protected from accidental sale/drop. No duplicated item when menu closed or repeated press.
- **Gather** finite nodes with ID/yield/remaining/regrowth time; authored hub stock sufficient to inscribe AND cast, recovery and optional routes. Only remove accepted amount, no infinite E stock. Material traits and journal discovery. Seeded loot once per node/enemy, guaranteed required shard/rune; no roll fishing by reentry.
- **Five mouths economy**: material shared by spell, food, fuel, forge, ward. Emberroot for ASH, broth, oil, staff and ward; rimecap cooling/quench/ice; spores aura/lighting/ward, moss packing, stone glyph/forge/ward, bell bronze shadow. Make preparing and leaving a choice; no pointless item variants.
- **Gear/forge**: existing six forge recipes (Emberheart Staff, Long-Wick Lantern, Dry-Weather and Spore-Woven Mantles, Hearth Wick, Arch Keystone). Actual blueprint/station/material req, gear effect on reach/light/status/ward. Weapons/armor and consumables follow same transactions; upgrade capabilities, not a random 40-stat loot grind.
- **Trade/consumables**: workshop stock with actual cost, limited restock via resident schedules, healing broth/patch, refill oil and fix ward; no arbitrage duplication. Optional resident tasks reward useful ingredients/blueprints. Real survival loop only if player's health and healing matter.
- **Death/extraction**: safe refuge checkpoint, keep learned words/quest facts/banked gear; raw materials carried at risk, clearly communicate loss, no essential item loss/softlock. Restore fair starter resources when needed, preserve meaningful prep, real death/retry state. Save/continue after bank and resume from defined safe checkpoint.
- **Progression**: discovery and crafted capabilities unlock new reachable paths, lore and stable equipment, not endlessly increasing numbers. Ward stages respond to real beat completion and changes in fixtures, route access and NPC behavior. First Light cold brazier -> Quiet Arch shard -> deeper choir/seal -> homecoming. Current room demos don't fulfill those quest beats yet.

## 9. Exploration, procedural worlds, quest and persistence

Auvren atlas has 17 zones/21 place cards; Orravel/Vessan are actual surface, Nereth seven room modules and three authored route variants; Ossair deepest sanctum. Rellun/Serev future expansion. Keep authored room quality and traversal, not infinite procgen.

- Every room gets bidirectional physical sockets/spawn/elevation/door; safe escape, local camera cutaway, no Enter teleport outside debug. Save room-local harvested nodes, new terrain states, opened locks, enemy deaths, loot and events, never stale physics/GPU handles. Actual scene transitions restore presentation bank and preserve pack.
- Modular room template has stable id, role, bounds, entrance/exit socket, tags, collider/nav, enemy/resource slots and genuine hooks. Generate connected seeded authored grammar/graph with locked path only if required word/material is guaranteed obtainable. Separate deterministic topology, placements, enemy/loot streams; bounded retries, fallback known graph. Guarantee return even if spell materials spent. Test ≥1,000 graph/loot feasibility seeds, actual physical socket paths on representative layouts. Current deterministic staged walk is not that generator.
- Encounter choices/optional vaults, readable map and discovered room ledger, fog and exploration cues, known return path and current objective; reward deliberate exploration, not empty wandering. Reuse same reaction/material discovery across combat and puzzles.
- Quest graph stable beat/prereq/fact/event, one-time reward receipts. Production quest item, discovery, cast contact, dialogue choice, enemy death and gate interaction write real facts and local deltas. Quests react to player actions and resident memory, not captions or learning word alone. Stage 1 physical hearth, stage 2 shard/arch, stage 3 seal, stage 4 actual ending. Keep optional rumors/favors/replay branches after first finish.
- Save/version: stable seed/graph, pack/resources, learned words, equipped gear, quest facts/room deltas, settlement upgrades, resident clock/goal/choices and latest safe checkpoint; local durable storage with atomic write/checksum/version validation/migration, corrupted gracefully. Separate settings. Rebuild handles and paths on load. Test native restart/browser refresh, duplicate quest rewards, death/resume/continue, reentry and new game. Continue shown only with valid save.

## 10. UX, controls and onboarding

Current controls: WASD/arrows, Shift run, Space dodge, Q climb, click/J strike, F/RMB guard, 1–7 weapons, E gather/gate, T talk, K inscribe, L cast, Tab next spell, B spellbook, N journal, G grimoire, C/X clothing lab, V camera, F3/F4 performance; Enter starts and remains dev shortcut deeper into crypt. Do not describe future mappings as current.

Target remappable action map: move, aim, primary basic attack, spell, guard, dodge, run, climb, context interact (one chosen nearby door/station/NPC/item), equipped word slots, inventory, spellbook/journal, map and pause. Unify T/E only after reliable context priority and precise on-screen prompt; keep combat and gear mapping consistent. Debug lab explicit. Gamepad (and touch if justified) emits same actions, no separate gameplay. Keyboard navigation always works; avoid browser shortcuts.

HUD: health/focus/stamina/lantern and item availability, selected word/weapon, nearby action, one real objective, compact status. No dashboard, constant floating nameplates, cryptic costs or waterfall of prompts. Title living scene, Begin/Settings and valid Continue; pause no mutation. Accessible scalable inventory/craft panel with obvious choices, exact cost, reasons/expected effect; dialogue line/pick/back/exit; quest journal and discovered map. Warm ivory/dark slate, consistent type/icons, strict 4/8/12/16/24/32 spacing, highlight keyboard focus, clamp to safe viewport. Contextual tutorial by actual action receipts, dismissible controls and help, visible consequences. Settings audio buses, brightness, quality/scale/TAA, reduced motion, hit shake/flash, color-independent telegraph, text scale/remap. Validate focus loss and safe pause/blur, no attacks behind menus.

## 11. Engineering and acceptance

- Use pinned toolchain, supported launcher and scoped tests. Real native input replay, pure transactions, asset parsing, gameplay frames at real camera; no source-only or screenshot-only completion. Worktrees and separate TMPDIR/BONES_SESSION/cache to avoid concurrent collisions. No premature release/CI on every docs push.
- Quality target 1080p60 on user's Mac (16.7ms average, p95 <20–25ms; usable 30fps tier); measure CPU/GPU, p95/p99, memory/asset counts, loops/reentrancy. Actual existing software render and WebGPU export not hardware qualification. Measure actual download compressed pack, raw sizes and wasm; first-load progress and budgets. Culling/instancing/small maps and bounded AI, lights, cloth/particles; optimize based on measured profiles. 150k visible tris/150 draws first hypothesis, not hard guarantee. No ray tracing/AAA fluids/unbounded crowds until useful.
- Native check: sh tools/court.sh check, play opens title→Orravel, NOORIGIN_COURT=1/COURT_CAST=1 training, NOORIGIN_VILLAGE=1 KIT_MENU=play direct surface; replay/gear/footwork/cloth, village_gate, climb_route, resident_dialogue, title settings and roundtrip. Web export: sh tools/court.sh web. Real Mac Chrome/Safari and native validation, browser focus/device loss/audio, actual package ZIP, repeat load/resume and room transitions; no false performance claims.
- Jam official [rules](https://joinaigamejam.com/#/rules)/[FAQ](https://joinaigamejam.com/#/faq): last reported ≥15 minutes gameplay, trailer max 60s with ≥30s unedited, deadline Jan 29 4:59pm AEDT. Verify updated rules/eligibility and credits/source/licenses before submission. New project; old game material only as explicitly allowed, ask organizer if previous design consultation ambiguous. No published release/submission without owner decision.

## 12. Agent-ready implementation packages and exit gates

Single integrator owns game/no_origin/no_origin.blood orchestration and shared contracts. Contributors choose one slice, state file ownership, branch from same verified SHA, use separate worktree, document hook instead of overwriting Game, and supply tests, real replays, known limitations. Data alone is not gameplay. No broad engine fork. Parallel tasks use same stable content/scene IDs. **P0** first coherent story/exploration/combat, **P1** polish/breadth, **P2** after complete campaign.

| ID | Work package / preferred source boundary | Depends | Completion gate |
|---|---|---|---|
| FND-01 P0 | Mac/WebGPU qualification, build/QA tools | opening | actual Mac hardware native + browser input/visual/profile |
| TERR-01 P0 | Heightfield terrain, cliffs, step/crate/door anchors, scenes | opening | real elevation and capsule traversal, measured slope, gate + return replay |
| MOVE-02 P0 | Movement/IK/step/ledge/landing — motion, climb, equipment/contact hooks | TERR-01 | actual 22cm step and 62cm crate climb/down, reject unsafe geometry and interrupted climb |
| NPC-01 P0 | Resident schedule/nav/dialogue — residents/gallery/UI | terrain | Maren/Pell move to jobs/rest, actual branches and spell-conditioned facts; no false quest completion |
| NPC-02 P1 | Needs/job reservations/social goals/day/night and saved world behavior | NPC-01, SAVE-01 | resident reacts to danger/ward, occupied workstation waits/replans, time resumes deterministically |
| INT-01 P0 | Interaction/entity stable IDs/resolver and affordances | terrain/NPC interfaces | exact target priority/LOS, one receipt, physical portal/station/talk/gather/pickup |
| ECO-01 P0 | Finite gather, pickups, inventory view and atomic transactions — sim pack | INT-01 | quantities/remainers, real nodes, exhausted/full tests; no infinite stock |
| MAG-01 P0 | Discovery, station, explicit ingredient-based spell crafting — sim/content, UI | ECO-01, INT-01 | legit ASH and STILL, invalid/insufficient denies with correct receipt; equip known spell |
| COM-01 P0 | Authoritative player health/armor/iframes/status/death and real weapon/projectile sweep | MOVE-02, shared magic event contract | damage once, walls block, guard and dodge tangible, death terminates, recovery safe |
| MAG-02 P0 | Material/local reaction and environment delta — sim/react + level adapter | MAG-01, COM-01 | real Cinder hearth/web, Rime ice/thaw, localized not room-global, casts/spend correct |
| COM-02 P0 | Real guardian/burrower AI, telegraphs, loot in crypt | COM-01, INT-01 | real first fight, attack slots, guaranteed shard on defeat, optional escape |
| WLD-01 P0 | Physical room sockets/return/branch/state — scenes/world/portal adapter | INT-01/TERR-01 | bidirectional actual portals, no global Enter in shipping route; preserve pack |
| QUE-01 P0 | First Light and Quiet Arch quest event/ward fixtures and Maren/Pell reactions | NPC-01, MAG-02, COM-02, WLD-01 | actual first light, real guardian shard/return, two once-only beats, blind 5–10m run |
| UI-01 P0 | Resource HUD/context prompts, pack/craft/journal UX | INT-01, ECO-01, MAG-01 | visible true state/choices, clear unavailable reason and keyboard navigation |
| SAVE-01 P0 | Save/continue/checkpoint/death/deltas | ECO-01, WLD-01, COM-01 | reload/resume, corrupted/old schema, no double award, recover at refuge |
| PROC-01 P1 | Authored room socket generator, seeded encounter/resource feasibility | WLD-01, QUE-01 | ≥1000 solver seeds, multiple real routes, no softlock |
| ECO-02 P1 | Forge/consumables/trade/gear upgrades | ECO-01, MAG-01, NPC-01, SAVE-01 | true health/fuel/equipment effects, finite stock, meaningful cost |
| COM-03 P0 | Sporecaster and Ossair Cantor with verse counter patterns | COM-02, MAG-02 | live boss/fight and unique seal, safe return |
| QUE-02 P0 | Full deeper expedition, Drowned Choir/Homecoming, ending | QUE-01, WLD-01, COM-03, SAVE-01 | complete 20–25m first run ≥15m, story resolves and real restoration |
| ART-01 P1 | Original models/wardrobes/terrain/crypt props/materials and characters | actual room list | captured camera scale/rig/import/provenance, cohesive cel look |
| ART-02 P1 | Night lighting/GI/shadows/occlusion/effects/profiling | TERR-01, ART-01 | actual real-device captures and genuine rebake, avoid muddy shade |
| ANI-01 P1 | Movement/combat/NPC animation, cloth/facial and real contact polish | MOVE-02, NPC-01, COM-01 | distinct role poses, real alignment, natural contact/turns, bounded cloth |
| AUD-01 P1 | Spatial SFX, ambience/approved original adaptive music | COM-01, INT-01 | cues on actual event, no duplicate, user volume and browser gesture |
| UX-02 P1 | remapping/gamepad/settings/accessibility/title polish | UI-01, SAVE-01 | focus/blur/reduced motion/readability/settings and safe Continue |
| QA-02 P0 | Playtest full campaign, target devices, packaged browser, rules release | QUE-02, SAVE-01, UI-01 and chosen polish | 3 blind players complete, performance and package pass, truthful trailer/provenance and user approval |
| EXT-01 P2 | Rellun/Serev and broader regions, social/jobs/economy/reputation, additional gear/runes, quests, replay challenges | QA-02 | extends same typed contracts, no rewrite or blocker to core |

Suggested sequencing, not guaranteed dates:
1. **Opening foundation** (current): real terrain/climb, two autonomous residents/conversation; calibrate on Mac.
2. **First Light**: INT, ECO, MAG and real brazier/quest/UX. Complete 5 minutes without developer keys.
3. **First expedition**: physical crypt exits, live guardian, Rime and shard return, actual survival/recovery. Complete 10–12 minutes.
4. **Full arc**: deeper choice, forge/refuge, live Cantor, ending and persistence. Aim complete by Jan 21, not more breadth.
5. **Polish/qualify** until Jan 27 target ready (Jan 29 deadline): actual target hardware, testers, balanced controls and audio, real package/trailer. Cut speculative additions if time/bugs threaten complete run.

## 13. Source and review discipline

Pinned engine [Kit](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/engine/kit), [phys](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/engine/phys), [nav](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/engine/nav), [anim](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/engine/anim), [scene](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/engine/scene), [gfx](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/engine/gfx), [vfx](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/engine/vfx), [mixer](https://github.com/spacemandev-git/bones-games-engine/tree/v0.11.0/engine/mixer), [agent tooling](https://github.com/spacemandev-git/bones-games-engine/blob/v0.11.0/docs/AGENTS_GUIDE.md); [Blood](https://github.com/anomalyco/blood). Use official first-party docs/source and test borrowed capabilities, not claims. In review: exact commit/build/replay, observable result and limits; how long to meaningful decision, where player stuck, how understood magic/telegraph, why risked next room or retreated, death cause and whether they want another run. Fix friction before piling on more systems.

### Integrated opening milestone evidence (2 January)

The terrain/climbing/resident extension of PR #4 passed the combined pinned source check: **76 pure + 77 native game tests = 153**, all 108 recipes. Native actual Game replays (drawing disabled) verified: 625 frames from spawn to elevated gate, narthex and back; 460 frames walk onto .22m step, Q climb at tick 296, settle on .62m crate at tick 334, walk off and return to grounded floor by tick 380; 175 frames open Maren conversation, select advice branch, return to root, close; 4200 frames show both residents travel to work/rest and day clock wrap, including Pell ascending to 2.28m then descending. Four prior feel-lab replays also passed. The current traversal and NPC vertical slices are implemented; the larger job/needs/dialogue quest and game content packages remain as specified. No actual Mac hardware performance sign-off or fresh GI bake.

The final extension WebGPU export also exited successfully using LLVM/LLD 23.1.9; all eight selected updated scene, cliff, crate, title, Cinder and resident assets compared byte-for-byte to runtime source. Actual browser play remains a target-device check.
