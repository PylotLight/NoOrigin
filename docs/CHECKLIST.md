# No Origin — production checklist

**Companion to [ROADMAP.md](ROADMAP.md).** The roadmap is the plan; this file is
the live status of it. Update the status column as work lands, and keep the
verification commands green.

**Branch:** `content/buildout` is the content/systems build-out branch.
`main` carries the legacy prototype and the roadmap; `game/` is the Bones
production workspace (feel lab, motion, content).

**Status legend:** `done` · `partial` · `todo` · `blocked (reason)`.

## Current opening / integration baseline (2 January)

The older checklist below is historical progress for the court lab; the
new [active game-wide roadmap](ROADMAP.md) §12 is the authoritative next-task
matrix with priorities, dependencies and observable acceptance. In
particular, the surface village, live title, new night lighting, real
elevated cave road, deliberate climbing and Maren/Pell routine/conversation
slice are now integrated and validated in PR #4 (153 tests, 108 recipes and actual gameplay replays). Quest progression,
actual crypt encounters, crafting/inventory UI, persistent save and full
ending remain incomplete. See [surface](VILLAGE_SURFACE.md),
[traversal](TERRAIN_TRAVERSAL.md), [NPCs](ORRAVEL_RESIDENTS.md) and
[opening](PLAYABLE_INTRO_ROADMAP.md). The earlier milestone IDs below are
retained as history; do not interpret their outdated statuses as new tasks.

## Verification commands

From the repository root, use `sh tools/court.sh check` for the current Bones workspace and `sh tools/court.sh replay` to review movement at 1280×720.

For the older mirrored setup, the engine workspace is a pinned Bones checkout
(`~/.cache/bones/place/engine-afeb953e55956a96`, override with `BONES_ENGINE`);
repo `game/` packages are hard-linked into its `games/` — re-run
`tools/sync_engine.sh` after adding files.

```sh
tools/sync_engine.sh                                          # mirror game/ into the engine workspace
cd "$BONES_ENGINE" && BLOOD_TOOLCHAIN=0.0.28 blood check games/content games/motion games/no_origin games/sim
cd "$BONES_ENGINE" && BLOOD_TOOLCHAIN=0.0.28 blood test games/content games/motion games/sim games/no_origin
cd game/content && BLOOD_TOOLCHAIN=0.0.28 blood check && BLOOD_TOOLCHAIN=0.0.28 blood test && BLOOD_TOOLCHAIN=0.0.28 blood lint
```

`BLOOD_TOOLCHAIN=0.0.28` matches the workspace pin (Bones 0.11.0's documented
Blood version); the homebrew `blood` binary is newer and refuses the pin.

A root-level `blood test` (no scope) also sweeps the engine's own ~3800 tests;
on this machine the pinned checkout lacks two fixture dirs (`grafts/`,
`games/start_third/`), so `graft` and `kit` server tests fail with IoError
there — pre-existing, unrelated to `games/*`. The scoped line above is the
current baseline of 93 tests across content, motion, sim and no_origin.

---

## M0/M1 — engine, room and feel lab (owner: astra thread)

| ID | Task | Status | Evidence / gap |
|---|---|---|---|
| E01 | Pin Bones, Blood, LLVM; bootstrap + export script | `done` | Pinned engine checkout in `~/.cache/bones/place/`; Blood 0.0.28 toolchain; `game/workspace.blood` pins 0.0.28; studio build under `game/build/agent/main/`. |
| E02 | Test actual Mac WebGPU and native | `partial` | Native graphics libraries fetched and checksum-verified; upstream starter passes compiler check. **Gap:** no captured gameplay frame or hardware timing on the physical Mac yet. |
| E03 | Sim interfaces, input, events, content IDs | `partial` | Content IDs + typed defs now exist (`game/content`, this branch). **Gap:** tick loop, event queue and entity IDs in the production scene. |
| E04 | Iso orthographic camera in real scene | `done` | Approved 120% default, yaw 45°, pitch −32°, V for live tuning. Mouse rays intersect the floor at the courier's elevation. |
| M01 | Hero controller velocity/accel/sweep | `done` | Kit collision-driven Walker, `accel 30.0`; 8-heading normalization tested in `motion_tests.blood`. |
| M02 | Dodge, input buffer, focus/transition rules | `partial` | Strike buffering tested (buffer 6 ticks, single contact, blur cancel). **Gap:** dodge action, iframes, blur/focus transitions in the scene. |
| A01 | Character rig and original look in eight directions | `partial` | The Blender courier loads from `ash.glb`. Both mantle states use the same rig. Review `sh tools/court.sh footwork` at gameplay zoom for final sign-off. |
| A02 | Locomotion graph and contact events | `partial` | Mouse-facing Walker with continuous local velocity, gait blending, foot contacts and pose interpolation. Tests exercise eight directions at both speeds. Footstep events and visual foot-slide review remain. |
| A03 | Cast, dodge, strike, hit, death and sockets | `partial` | Palm attachments, bow draw, guard, spell release, roll, descending and rising sword arcs. The goblin has stagger and death clips. The hero still needs hit and death work. |
| G01 | Hero + stone/wood/foliage shader look | `partial` | Cel shading, lantern light and court fog. Occluded silhouettes are disabled to prevent doubling. **Gap:** day vs dark comparison sheet, band-count decision. |
| G02 | Lighting, cutaway roofs, map bounds, haze | `partial` | Sun/sky/fog + beacon lights in `court.scene`. **Gap:** occlusion fade/roof cut test. |
| C01 | Timeline, resource checks, target damage/LOS | `partial` | Windup/active/recovery + occlusion query (`court.hides`) + hit flash against one dummy. **Gap:** focus/stamina spend, damage formula, multi-target rules. |
| C02 | Projectile sweep and enemy telegraph | `partial` | Arrow and elemental projectile travel, goblin windup, stagger and recovery. Continuous projectile collision remains. |
| F01 | Original hit, cast, ward, dodge, pickup effects and audio | `partial` | Authored blade trail, cinders, spell impacts, ward seal and arrow effects. Several sounds and contextual cues still use engine donors. |
| L01 | Authored village and crypt modules | `todo` | Only the ward court exists. Content templates ready in `game/content/world.blood`. |
| L02 | Gather/craft/ward transaction; restore village | `todo` | Schema ready (recipes, ward stages); no sim transactions yet. |
| U01 | Fullscreen HUD, pause, context prompts, intro help | `todo` | Kit captions only. |
| Q01 | Vertical slice playtest/record/perf | `todo` | — |

## M3+ — systems and content (this branch's scope)

| ID | Task | Status | Evidence / gap |
|---|---|---|---|
| S01a | Content schema: typed defs + validation | `done` | `game/content`: defs, magic, inventory, world, characters, loot + 15 validation tests (`blood check`/`test`/`lint` green). |
| S01b | Deterministic loot rolls | `done` | `loot_roll` seeded weighted picks with guaranteed essentials; tested. |
| S01c | Spellbook/inventory/journal UI | `todo` | Read the content package; no UI yet. Needs no_origin dependency on `content`. |
| S02 | Survival/light + checkpoint/death policy | `partial` | Resources defined (health/focus/stamina/lantern/supplies); no spend/recover sim. |
| P01 | Dungeon graph/template generator/solver | `partial` | Authored crypt graph + 7 room templates with socket metadata; generator/validation loop todo. |
| P02 | Room transitions, nav, save state deltas | `todo` | — |
| C03 | Two additional enemy types + mini-boss | `partial` | Roster authored (guardian, burrower, sporecaster, drowned cantor) with roles/telegraphs/drops; rigs, AI and animation todo. |
| N01 | Narrative, NPCs, ward restoration, ending | `partial` | Beats, ward stages, knowledge, dialogue drafted; scenes and village changes todo. |
| U02 | Accessibility/rebinding/quality/settings | `todo` | — |
| T01/T02 | Campaign replay + playtest; release QA | `todo` | — |

## Content build-out checklist (branch `content/buildout`)

- [x] Pull every table the roadmap names (ItemDef, TraitDef, EssenceDef, FormDef, ModifierDef, RecipeDef, SpellDef, ActionDef) into typed Blood structs.
- [x] Author the curated first recipe table (6 recipes, 2 uses each, discovery sites).
- [x] Author the action tuning sheet from ROADMAP §5 (hero + enemy timelines, dodge iframes).
- [x] Author statuses with stack caps, intervals and durations.
- [x] Author inventory: 12 slots, capped stacks, 5 resources, starting kit.
- [x] Author world data: 2 regions, 7 room templates, crypt graph, ward stages, 4 quest beats, 4 knowledge entries.
- [x] Author characters: courier, Maren, Pell + 4 enemies with roles, telegraphs and drops.
- [x] Author 8 loot tables with guaranteed essentials + deterministic seeded rolls.
- [x] Validation tests: ids/prefixes/uniqueness, grammar curation, timeline sanity, graph connectivity + return path, giver consistency, loot determinism, stack rules.
- [x] Sync tool (`tools/sync_engine.sh`) so engine checks see new files.
- [x] **v2 (overnight):** grammar v2 — shadow essence, trap form, chain modifier, shrouded status, cast costs on every spell.
- [x] **v2:** fractal atlas — 17 zones, 21 place cards, hook resolution, depth tiers, codex tracks.
- [x] **v2:** grimoire (12 Holding words + milestones), 5 rune fragments, 13 systemic reactions.
- [x] **v2:** five-mouths economy (8 materials × spell/food/fuel/forge/ward) + 6 forge blueprints.
- [x] **v2:** 3 route variants (ledger / flooded / bloom), connectivity-tested.
- [x] **v2:** Hollow Courier (other-delver channel); docs: RND, STORY, WORLD, PRESENTATION.
- [x] Wire `no_origin` to depend on `content` (package dep + first consumer): the court scene now reads `content.GRIMOIRE` — G cycles four pages of Holding words and meanings in the caption. Data path proven end to end.
- [x] Sim transactions (L02 core): `game/sim` package — pack state (slots/known/equipped/knowledge/beats/ward/lantern/supplies), gather `add` (merge-first, partial, never silent), atomic `take_exact`/`craft`/`spend_cast`, `equip`, `ward_refresh` recomputed from knowledge+beats+shards; 7 tests; engine 37/37.
- [x] Scene-side wiring: `no_origin` consumes `sim` — E gathers from the court's stock (stated remainders), K inscribes Cinder Bolt (craft → learn → ward_refresh), L casts (spend → flash); three-tier HUD: contextual stock marker in reach, 3–4 s transient notices with caption precedence, ward light that brightens per stage instead of a bar; controls hint teaches E/K/L.
- [x] Reaction sim for REACTIONS (trigger × state → result) against the pack and room state: `game/sim/react.blood` — `react(trigger, present)` resolves the table once as a global rule; `pack_conditions` derives the courier's contribution (carried oil, kept emberroot); `surprised` feeds the journal's "again?" shelf; 6 tests incl. full-table resolvability (all 13 rows fire on their own condition); engine 43/43.
- [x] Journal + spellbook **generation**: `game/sim/journal.blood` — `spell_page(spell)` reads the grammar (essence × form × modifier), the grimoire word/meaning, the recipe's reagents/station/uses and the cast cost straight from the tables; `spellbook(pack)` draws the inscribed pages; `journal_entries` files learned knowledge under the field track; `journal_track` headers all four codex voices. The court's inscribe notice now speaks in the generated voice. 6 tests (incl. every-spell-page-complete); engine 49/49.
- [x] Journal + spellbook **screens**: `ui.Shown` windows (`spellbook.ui`, `journal.ui`) over the generated pages — `@derive(ui.Shown)` view structs in `game/no_origin/views.blood`, built from sim's pages (`spellbook_view`/`journal_view`); B and N open them in the court and an open window lays the round aside. Empty states carry the action that fills them; each row's grammar or title is a `heading`, the details plain text (hierarchy). 4 tests (layout + render + the builder chain); engine 61/61.
- [x] Seeded loot stream per room (`LootTable.stream`: guaranteed pity + weighted picks, merged, stack-bounded) + `route_for_seed` + 1000-seed route/stream/connectivity test (P01).
- [x] Room template scene stubs for the slice rooms (L01): four `.scene` files (narthex, combat_cell, root_vault, cantor_sanctum), each placing its conditions as tagged entities. Content `ROOM_CONDITIONS` (room → condition phrases, all in the REACTIONS vocabulary, with a coverage test); sim `room_conditions`/`room_answer` (the whole loop: trigger × room × pack). The parser validates the stubs — `Ground.open` clean, a spawn present, every tag declared. Fixed four models that used finish names (`wood`/`cloth`) as materials; court.scene benefits. Engine 57/57.
- [x] **Crypt walk wired** (L01): `content.crypt_walk(route)` walks the variant's graph deterministically — at a branch it takes the first way to a staged room, passes through rooms without scenes, stops where the loop closes — and returns only the staged rooms in order (`crypt_walk` + `route_for_seed` + `spell_status` + `room_about`, 4 content tests). The court opens it: **Enter descends** through the four rooms (`Level.open` per room, pack/ward/journal riding along), gather works at the vault's seam, and a cast in a room fires `room_answer` — the spell's own status (`status.burn`) meets the room's conditions, so the spore bed bursts, the frozen ground thaws, and the narthex keeps its silence (the silence is data: no row names it). A scene test proves every walked room opens with a spawn. Engine 66/66.
- [x] **Balance pass**: `game/content/balance.blood` — the tuning sheet with units beside every rate: focus 30 @ 2/s, stamina 60 @ 6/s, lantern 100 with tier drains 4/8/14 per 10 s, oil +25, flat armor mitigation floored at 1, `tier_for_room`/`drain_for_room`/`walk_drain`/`spell_focus` reading the authored tables. `game/sim/balance.blood` — the transactions that move them: `spend_focus`/`spend_stamina` (a pool that cannot pay refuses), `rest`, `refuel_lantern` (at full light the oil keeps its worth), `lantern_watch` (auto-refuels at the gutter). The court wires them: casts gate on the spell's own focus price, pools rest once per second, the lantern spends its tier's drain per watch in the rooms. 7 tests hold the commitments (mitigation, payable costs, the descent's authored price of 30). Engine 73/73.
- [x] **FX/SFX donor pass** (F01): `game/content/fx.blood` — 20 cues (5 story beats, all 13 reactions, 2 lantern events), each naming its donor from `library/effects` + `library/sounds` and its reason, every reaction's `about` echoing its own table entry; `reaction_cue` maps reaction → cue. `court.scene`'s fx entity teaches the kit all 20 by name (the court is always open, so rooms inherit them); the court fires `cue.cast`/`gather`/`inscribe`/`ward`/`descend`, each room's answers by reaction id, and the lantern's dark/refuel transitions — an unknown cue says so once in the log and otherwise does nothing. 5 tests (cue coverage, reaction coverage, the court/library pairing); engine 78/78.
- [ ] Balance pass: damage formula with armor, focus/stamina economy, lantern drain per depth tier.
- [x] Bloodshot cinematics branch: attempted locally — fast on this Mac (3–7 s/frame at 1280×720/192 spp); six sample renders archived in `docs/renders/`.
- [x] **Art bible v0 → v1**: palette locked as roles; the eight `.mat` recipes authored under `game/no_origin/assets/materials/` (cobble_lane, mossy_stone, carved_glyph, root_wood, frozen_pool, spore_bed, lantern_glass, hearth_ember) and wired — court terrace + beacon braziers, the threshold rooms' floors, the narthex glyph wall, the vault's spore beds and root seams, the sanctum's frozen floor. Material doctrine added: wear where physics puts it, value floor with hue in every dark, roughness bands per family, one recipe per family re-tinted to palette tokens. A test compiles every recipe (`mat.compile`) and parses every wired scene. Engine 79/79.
- [x] **Rime at the narthex; the walk grows past the slice**: the cast word becomes courier-held state — `g.spell`, **Tab turns the word**, and inscribe follows the ledger (`sim.next_recipe`: the first unpaid recipe the pack can pay for, so gathered rimecap buys Rime Bolt after Cinder Bolt). Casts ask the room with the word's full stimulus (`sim.spell_answers`: the spell and the mark it keep), so `spell.rime_bolt` × `wet ground` answers at the glyph wall — STILL, "what holds a lunge" — while the narthex's silence stays silence for Cinder. `junction`/`treasure_hollow`/`shrine` stubbed and staged: the walk is six rooms (the bloom's detours through the vestry, seven), the descent's authored price 42 (50 on the bloom), the junction in the shallow dark's tier. New lookups: `recipe_spell`, `spell_cast_item`, `spell_knowledge`. Engine 87/87.
- [x] **Detail pass and the first game renders** (owner ask): the paving reworked to staggered slabs with per-slab tint (astra), the wall given a recessed mortar bed, three staggered courses and per-block size variation, the tree a dark inner crown behind a lighter outer one — "few triangles per detail" (RND run 13). A hand-jointed lantern light, a persisted camera system (V panel, zoom/tilt/lag, saved view) and the courier rig tests land with it. Three court renders at frames 90/252/432 archived in `docs/renders/` beside the six studies — the first renders of the shipped game. Engine 87/87.

## Next actions (ordered)

1. **astra (E02/A01/G01)** Review the rigged courier in eight directions at the approved 120% zoom on the physical Mac. Record F3 frame times during play and check the tree ring at this framing.
2. **both:** the dodge — the one unwired consumer of the stamina pool (input binding + the enemy pass it punishes).
3. **both:** ambient emitters in the rooms and VFX tuning on the physical picture (the donor recipes are in; the feel is E02's).

*(Landed since the list was written: no_origin → content wiring `a47585b`; sim transactions `08472ec` + court-scene wiring `e75e566`; reaction resolver `cf26c47`; journal/spellbook generation `9896694`; room-template stubs + `ROOM_CONDITIONS` `00f7a4f`; journal/spellbook screens `ad5bbc6`; crypt walk; balance pass; FX/SFX donor pass; art bible v1; rime unlock + the wider walk; detail pass + game renders; Bloodshot attempt + renders `ad4ede2`.)*

## Known risks

- Engine workspace is machine-local (`~/.cache/bones/place/…`); a re-fetch re-creates it and drops the `games/content` member — `tools/sync_engine.sh` restores both.
- `game/` files are hard-linked into the engine checkout; a tool that rewrites files by rename (instead of in place) breaks the link — re-run the sync script.
- Physical-Mac qualification (E02) is the gate for everything visual; until then treat all render claims as headless-only.
