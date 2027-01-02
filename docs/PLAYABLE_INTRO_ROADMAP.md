# No Origin — playable opening and content roadmap

**Design and production handoff, 2 January 2027.** Source baseline: `content/buildout` at `20ca42fa`, after the first lighting, cast/cloth and golden-room merges. This is a plan for the actual Bones game, not an assertion that the campaign is playable yet. It translates [STORY](STORY.md), [WORLD](WORLD.md), [CONTENT](CONTENT.md), [OVERNIGHT](OVERNIGHT.md), and the live Blood tables into a build order. The immediate aim is a convincing first expedition, not more isolated test arenas.

## Current surface milestone

The live wayside title, walkable Orravel/Vessan surface, cave approach into Nereth, and return interaction are the first foundation for this plan. See [surface](VILLAGE_SURFACE.md), [title](TITLE_SCENE.md), and [approved names](WORLD_NAMES.md). The audit below describes the pre-pass baseline; finite resource nodes, quests, live crypt enemies and all four story beats are still implementation work. The current village residents now autonomously walk their schedules and have branching conversations, but do not yet complete quest beats; its hearth is lit, and Enter still advances experimental deeper rooms after the first cave. No intro quest completion is assumed.

## The opening pitch

**A fire can still burn, but it has forgotten how to keep the village warm.** The Courier arrives at Orravel with the only lantern the village trusts. Maren has a cold brazier, an unfinished ledger and a practical problem. Teach the player to read something, name it and change it: gather a root, inscribe the word ASH, and make that cold brazier burn. A useful little miracle, not a narrated history lesson.

Down the hill, water has forgotten its bed. Nereth is a church over a shrine over something older. The first real expedition discovers STILL at a damp inscription and brings home a keeper's shard. On returning, the wayside arch visibly holds its light. The player has already changed the world and has a reason to go deeper.

The mystery of the Courier's origin, the word in the lantern, Maren's mentor, and the Cantor's unanswered song are the story. Do not reveal the seal's true meaning in the menu, introductory dialogue, tooltip, or journal before the ending. The title is the question, not the answer.

**Creative scope:** rural dark fantasy, cel-shaded/anime character silhouettes, warm village versus cool wet chapel, magic as grammar, depth as vocabulary, survival through shared resources. Use the newly authored No Origin lore and assets only; this roadmap does not pull in old game designs, screenshots, or reference mocks. Keep the jam rules and any eligibility ruling separate from production acceptance. The current reported minimum is 15 minutes of gameplay; aim for a measured, complete 20–25 minute first run, with 15 minutes as a floor rather than filler. This supersedes the earlier 30–45 minute planning target for the initial jam build.

## 1. What is real today, and why the intro is next

| Area | Verified at baseline | Missing for a real opening |
|---|---|---|
| Runtime | `game/no_origin/no_origin.blood` runs the court and authored crypt rooms; original Ash rig, equipment, cast/strike/dodge, scene cameras, cloaks, particles and sounds. Earlier integrated checks: 132 tests, 105 recipes; WebGPU export built. | Native/browser playability and new lighting/GI still need actual Mac qualification. |
| Village | `assets/court.scene`: terrace, braziers, dummy and a staff stock prop. `npc_gallery.blood` can load Maren/Pell/Cantor GLBs with `COURT_CAST=1`. | No Orravel street/hearth/arch gameplay; gallery actors have no bodies, dialogues or quests. Cantor should not stand in the village. |
| Navigation | `Game.descend` on Enter advances a linear `content.crypt_walk(route_for_seed(0))` and ultimately returns to the court. All seven room scene recipes exist; the walk picks a staged route. | No physical entrance/return doorway, early extraction, player branch choice, navigable Vessan or persistent room delta. |
| Gathering / crafting | `sim.Pack`, `add`, `craft`, `spend_cast`, `next_recipe`, focus and lantern transactions; E gathers near one stock marker. B/N show generated screens. | E grants emberroot+rimecap repeatedly; K selects any affordable next recipe anywhere. No finite resource nodes, world discovery/station gates, explicit recipe selection or pack display. |
| Combat | Live court goblin, directional contact/VFX and reaction tests; goblin respawns. | `combat_cell.scene` burrower is `dummy.txt`; crypt enemy actors, damage/loot/death and boss resolution are not implemented. Current projectile endpoint and room-global reactions need localized collision/target resolution. |
| Story | `content.QUEST_BEATS`, `WARD_STAGES`, `CHARACTERS`, atlas, grimoire and fragments are typed; `sim.complete_beat`/ward refresh have tests. | No production caller for quest completion observed outside sim tests, no real conversation or rewards/ending, no campaign save/resume. The ward-stage light is still a generic effect in the court. |
| Physical magic | `surface_state.blood` has a tested room-local shallow freeze collider and thaw/movement penalty. Existing `reaction.rime_wetground` is triggered by Rime Bolt, regardless of its aim within the room. | Actual contact with a marked puddle must precede freeze. Wet ground must visibly affect route/footing; burning web and other table reactions need real state/geometry, not captions alone. |

The existing court is valuable. Keep it as a separate explicit **Training / Dev** route (`COURT_CAST`, replays, weapon comparison). The real **New Game** must open a designed village with a finite stock and safe stakes. The opening must not depend on debug keys or grant progress invisibly.

## 2. The first five minutes — from title to agency

The following beats target a blind first-time player. Timing is pacing guidance; measure on real players and shorten exposition before cutting the actual play.

| Elapsed target | Player's view / action | Narrative and teaching | Required actual outcome |
|---|---|---|---|
| Title (untimed) | A live view of the vale or hearth, drifting ash/leaves, smoke rising from a little lit lamp, deep hill silhouette. | The village is the menu. Small distant warmth against cold blue atmosphere; the title is calm, not a boss trailer. | Genuine time-driven world with independent cosmetic clock. No combat, quest/inventory change, fuel drain, or debug captions while menus are visible. |
| 0:00–0:30 | New Game dissolves to Courier beside Orravel's wayside lane at dusk. Follow a lantern to the hearth; control immediately. | No mandatory lore dump or voice-over. One quiet glance toward the cold brazier; natural ambient motion. | Walking, heading, camera and input work at once; a clear destination and readable exit landmarks. |
| 0:30–1:15 | Talk to Maren (E) at the ledger. She points out emberroot along the lane. | The cost of a word is matter. Learn interaction once. Sample new copy: “One root to write it. One to keep the fire.” | Overt goal appears in compact journal; marked gather points become discoverable; no automatic craft or reward. |
| 1:15–2:15 | Gather from 2–3 distinct emberroot patches; strike or dodge at the old practice dummy if desired. | Observe combustible matter, baseline staff and evade; Pell watches from near the arch. Never force a mimic fight. | Finite pickups, accepted/remainder counts, enough emberroot to craft **and** cast; a failed pickup does not consume the world node. |
| 2:15–3:15 | Inspect the dummy's old mark, interact with the hearth station and inscribe Cinder Bolt. | Reveal Essence=Cinder, Form=Bolt, ASH; a playable single recipe row before full spellbook. | `discovery.practice_dummy` recorded, `recipe.cinder_bolt` cost 1 emberroot, learns/equips `spell.cinder_bolt` and shows its per-cast cost. |
| 3:15–4:00 | Aim and cast at the cold practice brazier. | This is the first real systemic interaction. A white-hot core, rising orange flame, smoke, embers and light on the stones replace cold ash; Maren looks up. | Successful contact spends another emberroot and focus once. Brazier state changes; `beat.first_light` completes once, oil reward delivered once, hearth and lane warm at ward stage one. |
| 4:00–5:00 | Follow lantern row to the hill arch, meet Pell optionally, prepare oil/broth or keep remaining roots, then use the Nereth door. | “It's warmer when you're near.” Short line at most; let the player notice the third empty socket. The hill road is visibly the next area. | Default staff remains usable. Carry enough material to make at least one choice; E at physical entrance transitions with spawn/facing and no extra click. |

**First-time interaction map:** teach only move, E, J / click, Space, L, then B/N when their purpose is clear. Existing K, Tab spell cycle, weapon keys 1–7 and cloak lab remain useful during development; not all are introductory HUD essentials. Preserve current controls until tested remapping is ready. Replace the help-strip with small contextual prompts (near stock, NPC, station, door); add a dismissible controls page in Settings. Menus must work with keyboard and pointer, not mouse hover alone. Pause and lost focus must stop gameplay mutations.

### Sample storyboard, in actual 2.5D camera language

```text
TITLE / cold hillside                  NEW GAME / lane entrance
┌──────────────────────────────┐       ┌──────────────────────────────┐
│  dark chapel silhouette      │       │ trees / timber roofs / arch  │
│                   amber lamp │       │         Maren, cold hearth ● │
│ NO ORIGIN                    │       │         ^ walkable path      │
│ New Game                     │       │ Courier ◎   [E] Emberroot   │
│ Continue (valid save only)   │       │                         Pell │
│ Settings                     │       │ health / lantern   objective│
└──────────────────────────────┘       └──────────────────────────────┘
       same lighting and world              no test dummy in front
       not an exposed arena                 of main camera at spawn

FIRST LIGHT                            THE QUIET ARCH / narthex
┌──────────────────────────────┐       ┌──────────────────────────────┐
│ warm stone / dark blue lane  │       │ glyph wall       wet passage │
│ Maren →   glowing brazier ▲  │       │ old inscription    ~~~~~     │
│            ↑ real flame      │       │          Courier ◎           │
│          Cinder contact      │       │        lantern ◯    door →   │
│ Courier ◎                    │       │ exit ←       carved ice mark │
└──────────────────────────────┘       └──────────────────────────────┘
```

Actual camera angles and staging should use authored scene coordinates and recorded native game frames at gameplay zoom, not a pre-rendered 2D overlay that misrepresents play. A slight menu camera drift is enough. Freeze drift in reduced-motion mode. Settings return to the same menu; closing/resuming never restarts a run. Do not introduce Continue until persistence exists; hide it or explain why unavailable.

## 3. The first expedition and the whole jam run

```mermaid
flowchart TD
  T[Live title] --> V[Orravel — first light]
  V --> H[Vessan / Nereth threshold]
  H --> N[Narthex — read the glyph, safe Rime demonstration]
  N --> C[Combat cell — guardian / ward shard]
  C --> J[Junction — optional choice]
  J --> R[Root vault — gather / spore]
  J --> B[Treasure hollow — oil / rune]
  R --> S[Shrine — settle and decide]
  B --> S
  C -->|turn back after shard| N
  S -->|bank knowledge / return route| N
  N -->|climb| V2[Orravel — quiet arch]
  V2 -->|second expedition| H
  S -->|ward stage 2, ready| D[Cantor sanctum]
  D -->|seal / safe exit| N
  N --> V3[Orravel — homecoming]
```

Graph arrows are proposed gameplay routes, not literal edges currently implemented in `CRYPT_GRAPH`. Replace the debug sequence with explicit exit sockets, bidirectional return routing and a progression lock for the sanctum. Keep route/loot seed deterministic; optional rooms can be revisited without reissuing rewards.

| Time budget | Playable content / goal | System learned | Acceptance |
|---|---|---|---|
| **0–5 min — First Light** | Village above | observation → craft → cast → visible change | No compulsory fight, no inventory softlock, one completed quest. |
| **5–10 min — Quiet Arch descent** | Follow pilgrim stair and read Narthex glyph. Use a safe Rime opportunity, fight guardian in combat cell, take shard and climb home. Optional brief junction/root/vestry detour. | depth words, aim on targets, enemy windup, oil/lantern drain, gather/choice to return | No need to traverse the sanctum or every room before returning. Guardian 60 health and authored 0.6 s windup tuned with actual damage; ward shard guaranteed. |
| **10–12 min — return** | Place shard at arch; a held sentence lights. Maren records the returned word, Pell counts lights. Forge/workshop choice or craft a ward for next trip. | banked discovery, refuge, voluntary preparation | `beat.quiet_arch` stage 2 once, shard transaction once, actual checkpoint and relevant new route affordance. |
| **12–18 min — deeper** | Second route via junction to root vault **or** treasure hollow, then golden shrine. Read an additional word, try a spell with two uses. Optional Hollow Courier remains a later original content add-on. | spend or gather, sustainable stock, shrine safe decision, ward form | Junction is a physical choice; shrine can recover resources and return to home. At least one functional alternative puzzle: Rime makes a shallow crossing or Cinder opens a real web. No mandatory costly spell with no supply. |
| **18–23 min — Drowned Choir** | Enter sanctum; Cantor asks through telegraphed verse patterns. Respond with wards, break held guard with Cinder, take Glyph Seal. | learned grammar under pressure; not a pure DPS check | Live boss actor, defined windup and recovery, counter windows, reachable recovery stock; guaranteed seal and safe return. Boss state does not respawn or double grant. |
| **23–25 min — Homecoming** | Rekindle the great hearth; the seal is held warmth and the Courier's name. | action has consequence; choose what a word is for | Once-only ending, warm village state and ledger entry. Return to title / replay. Three ending variants are optional after the first Hearth ending works. |

If the first-loop scope takes the entire available budget, first finish First Light → Quiet Arch as a coherent internal milestone; it is not the full jam submission. Don't pad with walking through empty geometry. Later replay routes and other zones expand only after all four beats and ending reach the measured minimum with blind players.

### What the player discovers, not what the story explains

- **First Light:** Maren counts measured oil out loud; the ledger has twenty winters of marks, the brazier a soot ring. Pell isn't a quest gate. New dialogue should respect the tics in STORY §3. Avoid claiming every NPC knows the Courier's name just because Cinder was learned.
- **Quiet Arch:** static then changing glyph lines, an empty socket the player can approach before obtaining the shard. Learn the word by doing; not a codex block. Maren's missing mentor is suggested by a mark on the shard.
- **Drowned Choir:** folded altar cloth, poised water and a bell cue. Make the verse a readable combat event. Let the grammar carry the revelation, not a dialogue lecture.
- **Homecoming:** visible changes to lighting, NPC placement and warmth. Ledger records the Courier's choice. Preserve the four journal tracks and uncertainty about how the chapel sank. Show competing fragments only when discovered.

## 4. Engineering changes: from lab shortcuts to actual progression

Keep authoritative rules in Blood; presentation/particles observe events and cannot award items. Names prefixed "new" below are planned files/contracts, not existing code.

| Slice / owner boundary | Existing implementation to keep | Planned work and data locations |
|---|---|---|
| **I0 mode and scene ownership** | Kit menu, scene lifecycle, `CourtCamera`, native/wasm same `Game.frame`, existing replay scripts | Separate title cosmetic scene/clock from campaign state, load New Game's scene once, clear held input/cast, restore player camera. Add explicit gameplay route selection; keep old `KIT_MENU=play` court replay behavior or introduce a documented compatible dev selector. |
| **I1 village, interactions and dialogue** | `kit.Level`, `npc_gallery.blood` asset import, `CHARACTERS`, `world_atlas.blood` | New `assets/emberhollow.scene` with hearth, ledger, two NPCs, marked finite emberroot patches, practice dummy and brazier, wayside arch and physical exits. New `interact.blood`/scene registry for stable target ids (distance + LOS + active state, one E press → one action). New dialogue data keyed by character + quest state and world event, replacing gallery labels with actual conversation. |
| **I2 pure story state** | `game/sim/pack.blood`: `complete_beat`, `ward_refresh`, pack transactions; `content/world.blood`: declared beat stages | New `game/sim/campaign.blood` authoritative flags, discovered sites, opened gates, lit fixtures, spent nodes, rewards claimed, seed/checkpoint. Explicit predicates: practice observation + Cinder known + brazier lit; Rime learned + shard banked; seal acquired and returned; hearth restored. Existing stage 1 unlocks on knowledge alone; change to `beat.first_light` for campaign so the brazier is the causal pay-off, retain lab compatibility and update tests. Stage changes never occur in unrelated rooms. Reject out-of-order or duplicated quest claims. |
| **I3 resources and spell grammar** | `craft`, `spend_cast`, `motion.Cast`, `content.SPELLS/RECIPES/GRIMOIRE`, B/N pages | Craft explicitly chosen unlocked recipe at a real station, not global K. Split discovery knowledge from inscriptions, validate capacity/duplicates before consuming resources (currently `craft` spends before checking known/capacity). Introduce cast commit transaction checking known spell + focus + reagent together at release; never grant physical effects for failed/cancelled casts. Bind actual spell slot selection once weapon UI is resolved. Pack readout for remaining ingredients and costs. |
| **I4 physical effects** | `magic_visuals.blood`, `surface_state.blood`, `sim/react.blood` table, event-driven audio | Resolve swept projectile hits on actual fixture/creature/terrain; local target trait set, keep room-wide reactions only when explicitly environmental. Light brazier/consume combustible web/hold shallow puddle with matching physical state; burn/thaw updates persist appropriately. Tag safe exits so temporary terrain cannot trap player. |
| **I5 room transitions and survival** | Seven `.scene` recipes, `variants.blood`, loot streams, `sim/balance.blood` | New `expedition.blood` session mapping seed + stable room + arrival socket; exit E vs Enter dev stepping; branch selection + bidirectional return; retain stable item/target deltas and room ownership on reload. Budget oil, reagent, rest; actual health/supplies and damage transactions. Death restores sanctuary checkpoint preserving learned words, removes unbanked carried supplies; explicit handling for essential quest drops (respawn keeper/shard if lost, do not strand progression). |
| **I6 encounters and ending** | `goblin.blood` donor, `impact.blood`, authored `ENEMIES`, `LOOT_TABLES`, Cantor GLB | Generalize bounded encounter state to live Grave Guardian/Burrower/Cantor keyed by content id, spawn and reset per room. Read timings/health/armor/actions, replace goblin-only targets. Loot receipt exactly once on death/claim, guaranteed quest item always accessible even if pack full (protected overflow or retryable ground pickup). Actual boss verse and ward counter, no first-play boss arena shortcut. Ending flags and post-homecoming view, then save/replay. |

### Concrete first-run resource tuning (proposed, playtest before pinning)

- Starting kit is the existing content table, not a handout of every spell. Place **four guaranteed emberroot** in the opening village, with one controlled renewal/resupply at Maren only when the required first-light task cannot otherwise be completed. One cost to inscribe, one to ignite, two leftovers for optional practice or carry/food/fuel. No arbitrary infinite stock.
- Rime is discovered by reading the Narthex glyph, not by grabbing a rimecap from the village stock. Current `recipe.rime_bolt` uses hearth station and one rimecap, and casting costs another; the opening requires an intentional teachable path. Proposed minimal Narthex field writing station (new allowed station or a hearth-equivalent place explicitly authored into the content, not bypassing the station check), at least two guaranteed rimecap plus one optional spare, and safe shallow water as demonstration. If the player spends all caps, the path home remains accessible and stock resupply is bounded.
- The content table currently gives `frozen` status to Rime Ward, but `reaction.rime_wetground` specifically names `spell.rime_bolt`; opening uses that exact Bolt reaction. Ward remains an optional learned second form at the nave-equivalent pool (add `discovery.pool_nave` at an actual authored target, guarantee damp moss/rimecap). If Ward must also freeze, extend reaction data and tests explicitly.
- Real consumable recipes (broth/fuel/forge/ward) follow the economy table. Before they work, don't present disabled mystery buttons or promise gear crafted. Show real carried cost and alternatives. Lantern/focus/stamina rates are currently `content/balance.blood`, not the earlier prose; tune against measured expedition timing and allow safe return at zero light.
- Quest items cannot consume the last route to victory; do not delete a required reward because the 12-slot pack is full. All route variants maintain one accessible return and the same essential progression. Save a state after each banked beat, not in the middle of a cast or room load.

## 5. Scene and asset production order

| Priority | Work | Reuse / quality check |
|---|---|---|
| **P0 live title + hearth lane** | Compose one small hill village scene: asymmetrical timber Workshop, cold great hearth, practice brazier, lantern row, wayside arch, grounded emberroot patches. Stage camera toward the hearth/hill. Maren tends ledger, Pell wipes arch; animation cycles with modest body turns, reaches and independent idle, no static gallery pose. | Existing Ash/Maren/Pell original GLBs, arch/lamp/lantern and shrine atlas techniques. Use the fire pass for torches and later ASH; no faux bloom blobs or overlit ground. Title and opening are separate states, same visual identity. |
| **P0 narthex + first guardian** | Author the glyph wall as inscription not generic arch, wet path and actual door, contrasting torch pools, guardian silhouette with proper combat animation and readable floor telegraph. | Reuse seven golden shrine modules/material approach and courier weapon/contact pipeline; final art in actual scene, re-bake matching GI if changed. First dungeon viewpoint must give a route at the same zoom. |
| **P1 junction, root vault, vestry** | Physically distinct exits, layered roots, fungal beds, real web/locked chest, capel remnants, rare shrine rest zone. | Reuse module kit and wet stone. Distinct silhouettes and access rather than scatter decoration. Animation tests at walk/stop/strafe/attack/cast, floor motion and damp cloth. |
| **P1 sanctum/return** | Cantor adopted rig and original authored verse motion, underwater choir shapes, seal stone, homecoming hearth state/ledger. | Reuse gallery Cantor GLB only after validating combat rig and orientation. No idle gallery substitute for boss animation. Hero hit and death need real motion/receipt. |
| **P2 optional richness** | Water fog along controlled depth, small particles/stillness, roof occlusion, extra NPC gesture/wardrobe, variant route dressing, additional endings. | Make complete 20–25 minute campaign first. No full fluid simulation, RPG skill tree, giant open world, expensive cinematic cutscene or extra renderer. |

**Audio:** integrate existing `AudioDirector` and original runtime palette for light, gathering, discovery, gear, footsteps, combat and shrine ambience. Use distinct contextual cue on first real brazier ignition and arch renewal, keep repeated menus quiet. New approved original music, if available, has three cue boundaries: ambient village, exploration/tension in chapel, Cantor and homecoming; crossfade and user volume controls. No voice-over needed. Browser audio unlock is on a real user gesture; title audio cannot require microphone or autoplay permission. A silent start still gives complete visual feedback.

**Lighting/animation acceptance:** match before/after captures at 120% and current camera, not only cinematic beauty renders. Clearly lit protagonist silhouettes, volume/contrast separation between foreground and background, visibly rising irregular fire/smoke and transient local light when casting. View live flame, moving character, cloth and dodge at normal speed. Existing bake is not proof of correct new GI; regenerate only on supported hardware and compare native and WebGPU frames. Aim for p95 frame time ≤16.7 ms at the chosen Mac resolution/quality tier, with reduced effects/scale providing a usable fallback. Record actual p95/p99, quality settings, renderer, hardware and resolution. Prefer stable 30fps over an unstable 60 if the machine cannot meet the target.

## 6. Build checkpoints and acceptance gates

Land these ordered milestones as independently testable PRs, maintaining the existing test lab and pin (Blood 0.0.28, Bones v0.11.0). Treat tasks as gameplay gates, not estimated hours.

1. **Title production pass:** menu runs in real world, two minutes idle does not mutate campaign or create unbounded particles, no debug UI/combat, New Game resets once, Settings round-trip and reduced motion. Native + web actual start/input/resize. This can land before the campaign.
2. **First Light vertical slice:** pure quest validator and interaction/range/cost tests, real E-to-dialogue-to-gather-to-station-to-targeted cast, lit-state snapshot, reward and ward stage once. Full pack, early cast, missed cast, empty resources, repeated E, interrupted cast all tested. Source original village assets and scene; native screenshot/replay with no debug grants. New player gets a meaningful choice within 90 seconds and completes this goal without being told the keys.
3. **Quiet Arch vertical slice:** narthex, localized puddle, guardian and physical exit. Test safe return without all fights, spent stock on failed attempts, defeat and restart preserve appropriate knowledge, keeper loot claim once and stage 2 only after returning shard. Native replay starts at **New Game**, not arbitrary teleport/sim injection; include actual boundary navigation. Test several seeds and 1000 pure graph/essential-placement cases.
4. **Whole campaign:** alternate route, shrine bank-or-descend, live Cantor, one ending and real save/resume. Test actual player death, full pack, save validation/version migration, duplicate reward and malformed state rejection, aborted room loads, pause/focus resets. Three route variants remain reachable and deterministic, low-supply and combat-only paths don't silently deadlock. Continue visible only for valid save.
5. **Release qualification:** complete blinded playthroughs on Mac Metal and browser WebGPU, controller/keyboard accessibility, low/high settings, no render/input/audio leak after menu or transition; repeat actual route on fresh checkout. Record uninterrupted gameplay for the jam. Measure ≥15 minutes of substantive first-time gameplay; aim 20–25 with optional choices. Capture the menu and game itself, respecting the trailer rule independently. Main menu idle time, restarts and trailer do not count towards target gameplay.

### Verification commands and evidence

Run from root with the existing toolchain configured:

```sh
sh tools/court.sh check
sh tools/court.sh replay
sh tools/court.sh gear
sh tools/court.sh cloth
sh tools/court.sh web
```

These are the actual existing commands, not a campaign test claim. Preserve the archived replays. Add `tests/intro_first_light.txt`, `tests/intro_quiet_arch.txt`, `tests/intro_full_run.txt` only when the new inputs/scenes exist. They must drive production entrypoints and validate ordered events and state hashes (known spells, actual fixture state, room, quest claims, inventory totals, ward stage). Keep fixture-injection tests separate from player-input tests. Run browser output on a real WebGPU device, not merely compile; record wins/deaths, first-choice time, progress errors and voluntary replay.

GI comparisons use the existing helper, e.g. `sh tools/rebake_gi.sh court shrine`; new village and other changed rooms must be added to the helper's validated scene allow-list before baking. No old bake is silently overwritten on failure.

**Implementation order for the next work session:** I0 live title, then I1–I4 First Light. Give the art and mechanics a single playable milestone instead of building more unconnected content. The first useful review is a real five-minute playthrough from opening the app to seeing the brazier light.
