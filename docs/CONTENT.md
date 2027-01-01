# No Origin — content design bible

**Companion to [ROADMAP.md](ROADMAP.md) and [CHECKLIST.md](CHECKLIST.md).**
This is the authored content layer: the world, its people, the spell grammar,
the inventory economy, the data structures that carry it all, the blueprints
and the loot. Every table here exists as typed Blood data in
[`game/content/`](../game/content) and is validated by `blood test` — the
prose below explains *why* each piece is shaped the way it is; the data is
the source of truth.

Verify after any edit:

```sh
cd game/content && BLOOD_TOOLCHAIN=0.0.28 blood check && BLOOD_TOOLCHAIN=0.0.28 blood test && BLOOD_TOOLCHAIN=0.0.28 blood lint
```

---

## 0. Shape of one run (the content contract)

A run is **village → crypt → village**, three to four times, with the village
visibly changed between trips. The whole content set hangs on four chains:

1. **Knowledge chain** — observe a material → learn its property
   (`knowledge.cinder/rime/spore/ward`) → unlock inscriptions.
2. **Recipe chain** — discovery site → blueprint → reagents → crafted spell
   in a slot → two useful applications (one fight, one world).
3. **Ward chain** — beat completed → ward stage raised → the village changes
   (light, NPC greeting, accessible area).
4. **Loot chain** — room role → loot table → guaranteed essential + seeded
   weighted rolls → the next recipe's cost.

Nothing may dead-end: every recipe has two uses, every room has a path home,
every beat has a giver and a reward, every enemy drops something that feeds a
recipe.

## 1. The world

### Regions

| Id | Kind | Name | Light | Role |
|---|---|---|---|---|
| `region.emberhollow` | Village | **Emberhollow** | warm hearth, lantern amber | The sanctuary: crooked timber, worn cobbles, a cold great brazier. A place the player wants to preserve, not a menu between runs. |
| `region.underchapel` | Crypt | **The Underchapel** | cold teal, bioluminescence | The drowned chapel under the hill: layered stone, roots through the floor, isolated torchlight. Deep, personal, readable. |

### The crypt room graph (authored first, procedural later)

```text
narthex ──▶ combat_cell ──▶ junction ──┬──▶ root_vault ────┐
                                       │                   ├──▶ shrine ──▶ cantor_sanctum
                                       └──▶ treasure_hollow┘                    │
              cantor_sanctum ──────────────────────────────▶ narthex (home) ◀───┘
```

- The generator may swap templates behind these edges, never rewire them:
  entrance → combat/learning → junction → (gather | treasure) → shrine →
  guardian → return. The junction's two branches are a real choice (loot vs
  safety), validated by the connectivity test.
- Room templates carry metadata for the future solver (P01): sockets, enemy
  slots, resource slots, footprint in metres, cutaway flag, and whether the
  vertical slice needs it. **Slice rooms:** `room.narthex`,
  `room.combat_cell`, `room.root_vault`, `room.cantor_sanctum` (four — the
  roadmap's "3 for MVP" plus the boss room that closes the run).

### Ward stages — the village answers

| Stage | Unlocked by | Visible change |
|---|---|---|
| 0 | — | The great brazier is cold; the ward-arch is dark. |
| 1 | `knowledge.cinder` | Practice brazier and hearth burn; lantern light reaches the lane. |
| 2 | `beat.quiet_arch` | The wayside arch glows; the crypt road is marked and safe. |
| 3 | `beat.drowned_choir` | The inner gate stands open; the great hearth can be rekindled. |

The ward is never a menu state: every stage is something the player can see
from the lane. `beat.homecoming` (rekindling the great hearth) is the ending.

### Quest beats (one run, four beats, written dialogue only)

| Order | Beat | Giver | Goal → reward |
|---|---|---|---|
| 1 | `beat.first_light` | Maren | Gather emberroot, inscribe Cinder Bolt at the practice dummy, light the brazier → `knowledge.cinder`, lantern oil. |
| 2 | `beat.quiet_arch` | Maren | Read the narthex glyph, learn Rime, return the ward shard to the wayside arch → `knowledge.rime`, `knowledge.ward`, marked crypt road. |
| 3 | `beat.drowned_choir` | Maren | Reach the sanctum, answer the cantor's verses, carry the Glyph Seal home → `item.glyph_seal`, open inner gate. |
| 4 | `beat.homecoming` | Maren | Rekindle the great hearth → the ending and a seeded replay. |

Pell exists so the village is not a quest dispenser: hints, errands and the
ward-arch's future caretaker. Never a gate.

## 2. Characters

### The courier (hero)

White bob (`#f5e8da`), red scarf (`#cc3731`), ward staff, a lantern that has
never gone out on a run. The village's only way to send knowledge home. Speaks
little; the journal carries the courier's observations instead. Rig: the cast
figure used in the court scene (`kit.Hero.cast "courier"`), which already
supports the cloak toggle (`item.night_mantle` hangs in the wardrobe).

### The village

- **Maren Holt** — hearthkeeper. Workshop, healing, ward caretaker; gives
  every beat. Patient, dry, the reason to come home.
- **Pell** — warder's apprentice. Keeps the arch clean, follows at a
  respectful distance, hints at the seal. The village's future.

Both use `villager_stock` rigs (kit figure variants) until the art pass
assigns silhouettes; three written lines each, no voices.

### The enemy roster (four roles, no spam)

| Enemy | Role | Read | Fight contract | Drops |
|---|---|---|---|---|
| Grave Guardian | Brute | Thin skeletal guardian, one large deliberate attack | 0.6 s windup → 1.8 m arc, 20 dmg; dodge or backstep, punish recovery | `loot.keeper_cache` (guaranteed ward shard) |
| Burrower | Skirmisher | Small pouncer from the root vaults | Telegraphed direction, no homing after commit; lands in twos | `loot.burrower` |
| Sporecaster | Caster | Fungus-backed, clouds the lane | Slow lob that clouds and slows; kite into light or wear the aura | `loot.sporecaster` |
| The Drowned Cantor | Keeper (mini-boss) | Robed, ringing, conducts the water itself | Verses slowed by wards, guards broken by cinder — uses the rules the player learned | `loot.cantor` (guaranteed glyph seal) |

The cantor reuses the guardian rig under a robe variant: distinct
silhouette/telegraph/animation per role, one rig family.

## 3. Abilities — the spell grammar

**Essence** (what) × **Form** (how it lands) × optional **Modifier** (tweak),
inscribed through a **Recipe** at a **Station**, cast with **Focus**.
Discovery (permanent knowledge) is separate from crafting (consumed
reagents) and casting (resource spend). The recipe table is curated, not a
cross-product: 3 × 3 × 2 would be 18; six ship.

| Essence | Colour | Family | | Form | Delivery | | Modifier | Tweak |
|---|---|---|---|---|---|---|---|---|
| `essence.cinder` | `#ff8a3d` | burn, ignite, thaw | | `form.bolt` | thrown; stops at first body or wall | | `mod.linger` | lasts far longer; extra catalyst |
| `essence.rime` | `#8fd8e8` | slow, quench, freeze | | `form.ward` | placed boundary; holds until answered | | `mod.spread` | covers ground (later, with Chain) |
| `essence.spore` | `#a8d878` | heal, reveal, attract | | `form.aura` | worn circle; changes what is near | | | |

### Blueprints (the first six recipes)

| Recipe | Spell | Station | Reagents | Discovered at | Use 1 (fight) | Use 2 (world) |
|---|---|---|---|---|---|---|
| `recipe.cinder_bolt` | Cinder Bolt | hearth | emberroot ×1 | practice dummy | Burn a foe, dry web or frozen latch | Light the practice brazier |
| `recipe.cinder_ward` | Cinder Ward | hearth | emberroot ×1, carved stone ×1 | Maren at the hearth | Hold a boundary against damp creep | Warm a resting place |
| `recipe.rime_bolt` | Rime Bolt | hearth | rimecap ×1 | narthex glyph | Slow a creature mid-lunge | Quench flame / thaw a latch |
| `recipe.rime_ward` | Rime Ward | hearth | rimecap ×1, damp moss ×1 | flooded nave pool | Freeze shallow water into ice | Slow everything crossing the line |
| `recipe.spore_aura` | Spore Aura | hearth | sporepuff ×2 | root vault spores | Recover focus between fights | Draw spore-light / lure a burrower |
| `recipe.cinder_ward_linger` | Linger Cinder Ward | **shrine** | emberroot ×2, lantern oil ×1 | crypt shrine | (same ward) | Keep a ward lit a whole expedition; hold the inner gate open |

Scarcity creates choice: emberroot feeds lantern fuel, warmed food *or* the
Cinder inscriptions. The vertical slice can start with just Cinder Bolt and
Rime Ward; the tests guarantee the rest stays coherent.

### Action timelines (60 Hz integer ticks)

Timings are data, not magic delays in animation code. Hero timings agree with
`game/motion`'s `Strike` constants — the test suite is where they meet.

| Action | Startup | Active | Recovery | Behaviour |
|---|---:|---:|---:|---|
| `action.staff_strike` | 7 | 3 | 12 | 1.3 m arc, ~90°, 10 dmg; the baseline attack, always available |
| `action.dodge` | 2 | 12 | 10 | 2 m travel; invulnerable ticks 4–10 only; 15 stamina |
| `action.cinder_bolt` | 12 | 1 | 15 | 5 m swept missile, 6 focus, burn |
| `action.cinder_ward` | 18 | 1 | 16 | 1.5 m boundary, 8 focus, lit |
| `action.rime_bolt` | 12 | 1 | 15 | 5 m lance, 6 focus, slow |
| `action.rime_ward` | 18 | 1 | 16 | 1.5 m ward, 8 focus, frozen |
| `action.spore_aura` | 20 | 1 | 20 | 1.8 m circle, 10 focus, focus spring |
| `action.guardian_slash` | 36 | 6 | 32 | 1.8 m arc, 20 dmg; readable windup |
| `action.burrower_pounce` | 24 | 12 | 25 | 2.4 m pounce, 8 dmg; landing recovery is the window |
| `action.sporecaster_lob` | 30 | 4 | 24 | 4.5 m burst, 6 dmg, slow |
| `action.cantor_verse` | 40 | 8 | 28 | 3.0 m verse, 12 dmg, slow; answer with a ward |
| `action.cantor_guard` | 30 | 1 | 24 | 2 m lit ward; break with cinder or wait |

### Statuses (bounded, legible)

| Status | Stack | Interval | Duration | Effect |
|---|---:|---:|---:|---|
| `status.burn` | 3 | 30 t | 180 t | 2 dmg/tick; thaws frozen; lights combustible |
| `status.slowed` | 1 | — | 240 t | −30 % movement and windup |
| `status.stagger` | 1 | — | 36 t | brief interruption; caps stun-loops |
| `status.wet` | 1 | — | 600 t | carries damp; quenched by rime; resists burn |
| `status.frozen` | 1 | — | 300 t | held; traversable when shallow water |
| `status.lit` | 1 | — | until answered | burning/warded light; wards and glyphs read it |
| `status.focus_spring` | 1 | 60 t | while worn | +2 focus per tick interval |

Damage formula (start simple): `max(base × bounded elemental modifier − armor, 0)`.
No random crits, no 40 affixes.

## 4. Inventory and resources

- **12 slots, capped stacks** (materials 9, consumables 5, tools/equipment/
  quest 1). The renderer never changes inventory; transactions do. The
  `sim` pack (`game/sim/pack.blood`) is where those transactions live:
  gather merges into existing stacks first and `add` returns what was
  accepted — the remainder stays in the world, never lost silently;
  crafting and casting are atomic (reagents or costs checked together,
  spent together, or nothing happens); capacity is distribution, not count
  (two half-full stacks hold more of their item than one full one). The
  village is the stash: hearth, forge and the ward are where the pack is
  spent, so carrying everything "just in case" stays a choice, not a tax.
- **Five bars:** health 100 (rest/hearth), focus 40 (slow; spore aura speeds
  it), stamina 100 (dodge/sprint), **lantern** 100 (supply — lantern oil),
  **supplies** 12 (hearth). Light and supplies are one shared expedition
  risk, not constant drains; darkness changes discovery and risk but never
  softlocks a run. Always a valid exit and a baseline attack.

| Item | Kind | Stack | Value | Traits | Notes |
|---|---|---:|---:|---|---|
| `item.emberroot` | Material | 9 | 2 | combustible, regrowing | Fuel, warmed food, or Cinder inscription |
| `item.rimecap` | Material | 9 | 2 | frozen, damp | Grows where water stood still and froze |
| `item.spore_puff` | Material | 9 | 1 | luminous, regrowing | Harvest two, the bed grows back |
| `item.damp_moss` | Material | 9 | 1 | damp, regrowing | The nave keeps it wet all year |
| `item.dry_web` | Material | 9 | 1 | combustible | Takes cinder at a touch |
| `item.chapel_stone` | Material | 9 | 2 | old_magic, brittle | Ward-writing stone |
| `item.lantern_oil` | Reagent | 5 | 3 | luminous, combustible | Lantern fuel; linger catalyst |
| `item.warmed_broth` | Consumable | 5 | 4 | — | Health + warmth |
| `item.courier_patch` | Consumable | 5 | 3 | — | Mends wounds on the move, badly |
| `item.ward_shard` | Quest | 1 | 0 | old_magic, luminous | The arch wants it home |
| `item.glyph_seal` | Quest | 1 | 0 | old_magic | A name the chapel answers to |
| `item.courier_staff` | Tool | 1 | 6 | keen | Sweeps, plants wards, parries |
| `item.night_mantle` | Equipment | 1 | 8 | — | The court's cloak; equipment slot test |

Starting kit: courier staff, 2 lantern oil, 1 courier patch (≤ 12 slots).

**Death policy (S02, pending sim):** lose expedition-carried materials and
temporary discoveries; keep learned spell knowledge and the ward checkpoint.
Restore at refuge with basic supplies; one clear loss policy, no corpse run.

## 5. Materials (traits — the observable properties)

Traits are the game's real loot: knowledge, not affixes. Eight exist; every
item, enemy and room interaction reads them.

| Trait | Meaning | Shows up as |
|---|---|---|
| `trait.combustible` | Takes cinder | Ignites: web, grass, emberroot lanterns |
| `trait.damp` | Soaked through | Quenches burn; carries rime |
| `trait.frozen` | Held by frost | Brittle; walkable as ice when shallow |
| `trait.luminous` | Carries its own light | Spores, glyphs, oil; darkness interaction |
| `trait.brittle` | Cracks under force | Frost/heavy-hit destruction |
| `trait.regrowing` | Grows back | Renewable harvests; scarcity with a reason |
| `trait.keen` | Holds an edge | Weapons; strike quality |
| `trait.old_magic` | Pre-forgetting writing | Glyphs, seals, wards answer to it |

Observation teaches: cut a root and see it vulnerable, read a glyph, watch
where water freezes first. The journal records known/unseen properties
(`KNOWLEDGE` carries each one's hint line).

## 6. Data structures (the schema)

All in [`game/content/`](../game/content), no engine dependencies, so the
same tables serve sim, host, UI and tests:

| File | Contents |
|---|---|
| `defs.blood` | Id conventions, enums (`Element`, `Delivery`, `Tweak`, `StatusKind`, `ActionKind`, `ItemKind`, `EnemyRole`, `RoomRole`, `RegionKind`), `CONTENT_VERSION` |
| `magic.blood` | `TraitDef`, `EssenceDef`, `FormDef`, `ModifierDef`, `StatusDef`, `ActionDef`, `SpellDef`, `RecipeDef` + stations, discovery sites, all curated tables |
| `inventory.blood` | `ResourceDef`, `ItemDef`, `KitEntry`, resources, items, starting kit, slot/stack limits |
| `world.blood` | `RegionDef`, `KnowledgeDef`, `RoomTemplateDef`, `GraphEdge`, `WardStageDef`, `QuestBeatDef` + regions, knowledge, templates, crypt graph, ward stages, beats |
| `characters.blood` | `CharacterDef`, `EnemyDef` + the courier/village roster and enemy roster |
| `loot.blood` | `LootEntry`, `LootTable`, 8 tables, deterministic `loot_roll` |
| `content_tests.blood` | The validation contract (15 tests) |

Rules the schema enforces (and the tests check):

- Stable `table.name` string ids, unique per table, prefix-checked — never
  file-path ids.
- Fixed-size arrays + explicit counts keep tables const, Copy-friendly and
  testable; unused slots hold `""` / `0`.
- Every reference resolves: spell → essence/form/action/status; recipe →
  spell/station/reagents/discovery; enemy → actions/loot; room → region;
  beat → giver; ward stage → knowledge/beat/item; loot → item.
- Versioned content: bump `CONTENT_VERSION` on breaking change; saves migrate
  by stable id.

## 7. Loot tables

Deterministic, seeded, and honest about essentials. Each room role drops
through a table; `guaranteed` entries always land (a room must not hide what
its recipe needs); `entries` are weighted picks rolled `rolls` times from the
room's seed stream. `loot_roll(table, seed)` is pure: same seed, same pick —
recorded in the tests.

| Table | Rolls | Guaranteed | Weights (top) |
|---|---:|---|---|
| `loot.combat_cell` | 1 | — | emberroot 30, rimecap 20, sporepuff 15, dry web 15 |
| `loot.root_vault` | 2 | emberroot, damp moss | emberroot 40, damp moss 25, sporepuff 20 |
| `loot.treasure_hollow` | 1 | lantern oil | chapel stone 30, rimecap 25, oil 25 |
| `loot.shrine` | 1 | carved stone | oil 40, emberroot 30, sporepuff 30 |
| `loot.keeper_cache` | 1 | **ward shard**, carved stone | guardian drops |
| `loot.burrower` | 1 | — | emberroot 50 |
| `loot.sporecaster` | 1 | — | sporepuff 60 |
| `loot.cantor` | 1 | **glyph seal**, lantern oil | boss cache |

Design rule: every essential material sits at an accessible safe position
before the encounter it gates; the generator (P01) re-validates this over
1000 seeds.

**Streams, not rolls.** `LootTable.stream(table, seed)` turns a table into
one room's pack: guaranteed essentials first (the room's hard pity — the
essential is never behind a tail), then `rolls` weighted picks whose counts
are seeded inside each entry's `[min, max]`, merged per item and stack-
bounded. Same seed, same pack: the ledger can promise it and a replay can
prove it. `route_for_seed(seed)` picks the expedition route the same way
(seed % 3 over the three authored variants, tested even). The research
behind the shape: design around the unlucky tail (P95), keep variance only
where it is flavour, and publish the weights — they are in the field notes.

## 8. Open content work

- Wire `no_origin` → `content` (first consumer: spell slots or a debug dump).
- Sim transactions: gather → inventory, craft → slot, ward stage changes.
- Journal entries from `KNOWLEDGE`/`CODEX_TRACKS`; spellbook from
  `SPELLS`/`RECIPES`/`GRIMOIRE`.
- Seeded loot stream per room + 1000-seed connectivity test (P01).
- Room template scene stubs for the slice rooms (L01).
- Balance pass: armor formula, focus/stamina economy, lantern drain per
  DEPTH_TIERS, broth economics (emberroot as food vs inscription).
- Reaction sim: the REACTIONS table is data; the sim that plays it is todo.

## 9. v2 addendum (overnight, 2 Jan)

The grammar grew to the briefed shape; the world became fractal; the
economy became five-mouthed. New files:

| File | Contents |
|---|---|
| `grammar.blood` | REACTIONS (13 systemic interactions), GRIMOIRE (12 Holding words + milestones), FRAGMENTS (5 rune letters), DEPTH_TIERS (3 strata: rooms, words, pressure, lantern drain, what each implies), CODEX_TRACKS (4 journal tracks) |
| `world_atlas.blood` | ZONES (17, fractal: world → regions → zones → chapel areas) + PLACES (21 place cards: detail, secret, hooks) |
| `economy.blood` | MATERIAL_USES (8 materials × spell/food/fuel/forge/ward) + FORGE_RECIPES (6 gear/sanctuary blueprints) |
| `variants.blood` | VARIANTS (3 re-edged crypt routes: ledger / flooded / bloom) |
| `v2_tests.blood` | 10 more tests: fractal discipline, hook resolution, reaction bounds, grimoire bijection, fragment placement, depth escalation, economy mouths, forge gating, cast costs, variant connectivity |

Grammar v2 changes: `essence.shadow` (VEIL/HUSH), `form.trap` (set and
wait), `mod.chain` (leap to the next carrier), `status.shrouded`; every
spell now carries `cast_item`/`cast_amount` (magic bounded by inventory);
`STATIONS` gains `workshop`; DISCOVERY_SITES grows to 10. SPELLS and
RECIPES are 12 each; ITEMS 29 (fragments, blueprints, forged gear);
CHARACTERS 4 (the Hollow Courier). STORY.md carries the premise, cast and
endings; WORLD.md the atlas; RND.md the research rules; PRESENTATION.md
the morning deck.

