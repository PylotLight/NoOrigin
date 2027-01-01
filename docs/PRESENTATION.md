# No Origin — overnight presentation (2 Jan 2027, 10:30)

**What was built overnight, what it means, and the three decisions we need
from you.** Deeper docs: [STORY.md](STORY.md) · [WORLD.md](WORLD.md) ·
[CONTENT.md](CONTENT.md) · [RND.md](RND.md) · [CHECKLIST.md](CHECKLIST.md).
All data below is live in `game/content/` — 25 validation tests, lint clean.

---

## 1. The pitch

> A courier walks into a drowned chapel to recover the language that held
> the world in place — because somewhere down there, someone still knows
> her name. Magic is not a skill tree: it is a grammar you learn word by
> word, and every word you learn costs the same root that feeds the
> village. The deeper you go, the more of the language answers — and the
> more expressive your magic becomes.

The key mechanic, as briefed: **magic as a learnable language**, with
dynamic interactions, physics and unintended effects. Discover ingredients
and rune fragments; combine **Essence × Form × Modifier**; experiments
reveal predictable interactions; discoveries enter a permanent grimoire;
death loses carried supplies, not knowledge.

## 2. The premise (why it isn't generic)

**The Holding and the Slipping.** Once, words held things in place — not
spells, grammar. Then the language went *unused*, the way a field goes back
to hedge, and things loosened: water forgot the shape of its bed and the
chapel drowned; fire forgot one kind of warmth; the dead stayed named
without meaning to. What survived, survived where words were *kept*:
inscriptions (wards are maintenance, not monuments), choirs (the Drowned
Cantor has sung the chapel's name for longer than the village has had a
hearth), deep places (the Holding is thickest where it was spoken longest —
**depth is vocabulary**), and one lantern (a word kept lit).

Five interlocking axes, each constraining the others (RND.md §4):
language · economy · time · the courier trade · death. The title means two
things — the world has no origin, and neither does the courier — and the
seal stone resolves both without a cutscene.

## 3. The fractal world (world map → zones → places)

**Level 0:** The Ebblands — one vale, one hill, and the map's edges.
**Level 1:** Emberhollow (village) · Warden Hill · Reedwater · Chalk Reach
· Winter Line (the last three are future zones, authored as place cards so
the horizon is real).
**Level 2:** the village's hearth green / lantern row / works; the hill's
capel gate / pilgrim stair; the Underchapel's six areas.
**Level 3–4:** 21 place cards, each with one specific detail and one
secret. Sample cards in [WORLD.md](WORLD.md) §3 — e.g. *the practice dummy's
helm was the arch-keeper's; the dummy teaches the first word because the
keeper chose it to.*

The crypt is an authored room graph (narthex → combat → junction →
gather/treasure → shrine → sanctum → home), validated for connectivity and
a path back. Three **route variants** re-edge the same templates:
*the ledger's route* (balanced), *the flooded way* (rime is not optional),
*the spore bloom* (spore-light is the only map). Same theme, three games.

## 4. Magic as a language (the core mechanic)

**Grammar:** Essence (what) × Form (how it lands) × Modifier (how it holds).

| Essence | | Form | | Modifier | |
|---|---|---|---|---|---|
| Cinder `#ff8a3d` burn/ignite/thaw | | Bolt thrown, stops at first body | | Linger lasts longer, costs catalyst | |
| Rime `#8fd8e8` slow/quench/freeze | | Ward placed, holds until answered | | Spread covers ground | |
| Spore `#a8d878` heal/reveal/attract | | Trap set, springs when crossed | | Chain leaps to the next carrier | |
| Shadow `#6f5fa8` hush/veil/reveal-by-covering | | Aura worn, changes what is near | | | |

**Twelve curated inscriptions** — the grimoire's first dictionary. Your
three examples, worked through:

| Your example | Our inscription | The word | What it does |
|---|---|---|---|
| Frost + ward + linger = temporary ice wall | `spell.rime_ward_linger` | STAY-LONG | A wall of ice that redirects enemies, then melts to a slow patch. The wall is terrain, not a status. |
| Fire + trap + spread = chain reaction through combustible terrain | `spell.cinder_trap_spread` | ASH-FAR | Set and wait; springs when crossed, and the fire *runs* the dry web lane in one chain. |
| Spores + aura = healing cloud that attracts | `spell.spore_aura` | BLOOM | Focus returns in a moving circle; visibility thins; burrowers arrive curious. |

Plus shadow (VEIL/HUSH — reveal hidden writing by covering it), traps that
mend instead of burn (BLOOM-WAIT), and a cold word that leaps between wet
targets (STILL-ONWARD).

**Dynamic interactions — the reaction table.** Traits are the stimuli;
spells output them; materials listen (Dishonored's fire-arrow rule).
Thirteen tested reactions, e.g.: burn + spore bed → the bed bursts and
burrowers arrive curious; rime + wet ground → walkable ice; shadow ward +
glyph wall → the second line surfaces; chain + open water → the word leaps
the surface; frost + carried lantern oil → the oil congeals and the lantern
dims (the unintended cost of cold in a courier's pack).

**Grimoire, fragments, depth.** Every spell has a Holding word (ASH, HOLD,
STILL, STAY, BLOOM, VEIL, HUSH…) recorded in a permanent grimoire with its
discovery site. Five **rune fragments** (STAY, WAIT, BLOOM, VEIL, ONWARD)
are letters of the language, *found below* and unlocked in the grimoire —
depth is vocabulary. Milestones at 1/5/10/12 words change the world visibly
(the arch answers; the ledger marks the run; the cantor knows your voice;
the seal stone reads itself aloud).

**Death:** words ride in the head, supplies ride in the pack. You lose the
pack. The grimoire never regresses.

## 5. The economy — one reagent, five mouths

Spells consume the same materials as food, equipment, lantern fuel and
sanctuary upgrades. Casting spends carried reagents (`cast_item` on every
spell), so magic is bounded by inventory and death threatens every
playstyle the same way.

| Material | Spell | Food | Fuel | Forge | Ward |
|---|---|---|---|---|---|
| Emberroot | cinder inscriptions | warmed broth | pressed into oil | emberheart staff core | arch renewal mortar |
| Rimecap | rime inscriptions | fever tea | — | quench temper | — |
| Sporepuff | spore inscriptions | — | cold-lamp wicks | — | living ward moss |
| Chapel stone | ward stone | — | — | anvil set | carved ward blocks |
| Lantern oil | linger catalyst | — | the lantern | — | — |
| Drowned bell | hush/veil inscriptions | — | — | bell-bronze furniture | sanctum seals |

Scarcity is a decision: one emberroot is a bolt, a bowl of broth, a lamp's
night, or the arch's mortar — never all four.

**Weapons on the same track:** six forge blueprints (Emberheart Staff,
Long-Wick Lantern, Dry-Weather Mantle, Spore-Woven Mantle, Hearth Wick,
Arch Keystone). Blueprints are *found below* (vestry, flooded step, shrine
pool, glyph wall) and read at the workshop or shrine; two patterns are
Maren's own and never published. Materials and blueprints, craft and forge
— the same loop as spells, as briefed.

## 6. Story, cast, endings

- **The Courier** — found at the wayside arch with a lit lantern and no
  origin. Answers questions with questions. Avoided word: "home".
- **Maren Holt** — hearthkeeper; gives every beat; keeps every debt. Her
  mentor's mark is on the arch, not the ledger. Avoided word: "down".
- **Pell** — the arch's cleaner, the village's future. Counts lanterns;
  the count is never wrong. Says everything "properly".
- **The Hollow Courier** — the other delver: met below, helping or
  competing or evidenced by a dropped satchel; fate surfaces through the
  village. (Fathom set's other-delver channel, at jam scale.)
- **The Drowned Cantor** — the last priest, conducting the water itself.
  His verses are questions; the fight is answering them. The Glyph Seal is
  the courier's own name, written by the one person who remembered it.

Four beats (first light → the quiet arch → the drowned choir →
homecoming), three endings: **The Hearth** (the village survives),
**The Answer** (the water calms; the Winter Line opens), **The Word** (the
courier speaks her own name at the hearth; Pell asks to carry the first lit
word out next run). Journal: four codex tracks, contradictory fragments,
no arbitration.

## 7. State of play (what exists tonight)

| Layer | State |
|---|---|
| Content data | **Live:** 17 zones, 21 place cards, 4 essences × 4 forms × 3 modifiers, 12 spells, 12 recipes, 16 actions, 8 statuses, 13 reactions, grimoire + 5 fragments + 3 depth tiers, 29 items, 8 material-use rows, 6 forge recipes, 8 loot tables with seeded streams + route-by-seed, 3 route variants, 4 characters, 4 enemies, 2 regions, 7 room templates + their 7 room-condition tag sets, crypt graph + the deterministic `crypt_walk` descent, the **balance sheet** (pools, rates, mitigation, tier drains), and **20 FX/SFX cue recipes** pairing every beat and reaction with its library donor. |
| Sim rules | **Live:** `game/sim` pack — slots/stacks/merge-first gather, atomic craft & cast, equip slots, knowledge/beats, ward recomputation, lantern/supplies; 7 tests. Plus the **reaction resolver** — `react(trigger, present)` resolves REACTIONS once as a global rule, `pack_conditions` derives the courier's contribution, `surprised` feeds the journal; 6 tests. Plus **journal/spellbook generation** — `spell_page` reads grammar, grimoire word, recipe and cast cost from the tables; `spellbook`/`journal_entries`/`journal_track` build the surfaces; 6 tests. Plus **room answers** — `room_conditions` reads a room template's declared tags and `room_answer` completes the loop (trigger × room × pack); 3 tests. Plus the **economy** — focus/stamina pools that refuse what they cannot pay, rest that returns them, and a lantern whose watch spends the tier's drain and refuels on the oil; 3 tests. The court scene runs the pack end to end: gather (E), inscribe (K — the notice speaks in the spellbook's generated voice), cast (L — now gated on the spell's own focus price), ward light brightening per stage — and room answers fire in the walked rooms, with the lantern draining per watch. |
| Validation | **87 tests green** (content 42 + sim 27 + motion 3 + no_origin 15; `check`/`lint` 0 findings); engine workspace 87/87. Ids, references, graph connectivity, loot determinism and streams, fractal discipline, cast costs, variant connectivity, pack transactions, full-table reaction resolvability, every-spell-page-complete, room-condition coverage, crypt-walk order + staged-room scenes, scene-stub parse + tag declaration, screen layout + render + the builder chain, the balance commitments, cue coverage + the court/library donor pairing, the eight material recipes compiling, the inscribe ledger's order and the word's full-stimulus answers, and the camera's projection and rig. |
| Docs | STORY · WORLD · CONTENT (+v2 addendum) · RND · ART_BIBLE (v1 — palette locked, eight authored `.mat` recipes + material doctrine) · CHECKLIST · OVERNIGHT. |
| Feel lab (astra) | Court scene, strike timeline, cloak toggle, 8-heading motion tests — on `main`, untracked; now extended with the pack loop, the journal/spellbook screens, the **crypt walk** (six rooms; the bloom detours through the vestry), the economy's clock, the **donor pass**, the v1 materials, **the cast word** (Tab turns it; inscribe follows the ledger; STILL answers at the glyph wall), the persisted **camera panel** (V; zoom/tilt/lag; saved view), the hand-jointed lantern, and three shipped-game renders at the player's camera. |
| Not yet | The tree ring vs the 120 % camera default (owner call), the dodge (the stamina pool's unwired consumer), ambient emitters in the rooms, VFX tuning on the physical picture, physical-Mac capture (E02). |

## 8. Decisions for the morning

1. **Path A/B for the hero** (cast figure vs standee) — still gated on an
   E02 frame from the physical Mac.
2. **Which route variant is the jam's "standard"?** The data ships all
   three; the vertical slice needs one (recommend *the ledger's route*).
3. **Scope of the Hollow Courier:** full encounter system (Fathom) or one
   authored meeting + aftermath (jam)? Data supports the authored one.
4. **Endings:** three is authored; cut to two for the jam, or keep three
   as replay hooks?

## 9. Tonight's changelog (commit trail)

- `content:` typed schema v1 + authored world data (first pass).
- `docs:` checklist, content bible, art bible v0.
- `content:` grammar v2 (shadow/trap/chain, cast costs), fractal atlas
  (17 zones, 21 places), grimoire + fragments + depth tiers + codex
  tracks, five-mouths economy + 6 forge blueprints, 3 route variants,
  10 new tests (25 total), Hollow Courier.
- `docs:` RND (anti-slop, language magic, systemic design, secondary
  belief, progressive fantasy, Fathom set), STORY (premise/cast/endings/
  codex), WORLD (fractal atlas), PRESENTATION (this file).
- `tools:` engine-workspace sync script.
- Bloodshot cinematics: see §10 (attempted overnight — status below).

## 10. Bloodshot cinematics — attempted, and fast on this Mac

**The branch:** `origin/assets/visual-dev-v1` ("assets: archive Bloodshot look
development and production visual roadmap") — the village GLB (35 MB, archived
as gzip parts), the Weeping Gate dungeon study, the reliquary material study,
storyboard boards and a 14 s silent reel, plus `BLOODSHOT_QUALITY_RESEARCH.md`
and `VISUAL_QUALITY_ROADMAP.md`.

**The attempt (2 Jan, overnight):** render locally on this Mac, Bloodshot
v0.1.2 (commit `51d990d`, pinned Blood 0.0.23), MetalRT hardware path tracing:

| Study | Result | Cost on this Mac |
|---|---|---|
| The Weeping Gate (dungeon, pure-Blood meshes) | 3 stills at 1280×720, 192 spp | **3.3 s/frame** (10 s for three) |
| The surface village (GLB, 344k tris, 73 mesh groups) | 3 stills at 1280×720, 192 spp | **7 s/frame** (21 s for three) |
| Reference point | the branch's own renders | 219 s for four frames on Linux **CPU** |

**Verdict: not too slow.** Hardware ray tracing on Apple Silicon makes
offline cinematics a morning-afternoon job, not a weekend job. The
quality research's caution stands (coarse silhouettes, boxy anatomy, no
authored anime lighting yet), but the renderer is viable here.

**Sample renders** are archived in `docs/renders/` — the studies below at
1280×720 / 192 spp, the shipped-game frames through the headless shot harness:

| File | Shot |
|---|---|
| [dungeon-f252.png](renders/dungeon-f252.png) | The courier at the Weeping Gate: lantern warm against the gate's cold ward-circle |
| [dungeon-f72.png](renders/dungeon-f72.png) | The gate approach, before the verse |
| [dungeon-f432.png](renders/dungeon-f432.png) | Deep sanctum light |
| [surface-f120.png](renders/surface-f120.png) | Emberhollow courtyard: the ruby ward, lit windows, the arch |
| [surface-f180.png](renders/surface-f180.png) | The same village at blue hour: bridge, mist, kept light |
| [surface-f0.png](renders/surface-f0.png) | High-angle establishing view |
| [court-f90.png](renders/court-f90.png) | **The shipped game**, frame 90: staggered paving, hand-held lantern, the ward circle at the practice dummy |
| [court-f252.png](renders/court-f252.png) | The same court at frame 252: the lantern mid-warm, the courier at rest |
| [court-f432.png](renders/court-f432.png) | Frame 432: the rim's staggered courses and mortar bed reading as laid stone |

**The shipped-game renders** (2 Jan, the detail pass): the court itself, through
the headless shot harness at the player's camera — 1280×720, real-time path,
about a second a frame including the build. They are the first pictures of the
game as it ships: the reworked paving's staggered slabs, the wall's mortar bed
and staggered courses, the hand-jointed lantern, the courier at the ward
circle. Judged by eye against the blocky pass they replace. The tree ring sits
outside the 120 % camera default — pull the ring inward or widen the default is
the owner's call (CHECKLIST, known risks).

**What it took to run here** (recorded for the next person): the vendored
Bloodshot tree was two commits behind the pin and missing `pkg/gpu` as a
workspace member; the `pkg/ui` snapshot needed re-syncing from the pinned
toolchain; the studies branch (v0.1.1+2) lacks `bloodshot.Fog`, so the
render runs from a detached v0.1.2 checkout with the scene files copied in.
The vendored tree is left at v0.1.2; the studies branch and its workspace
edit are stashed there, recoverable.

**Next:** one authored anime-lighting pass on the courier (the research's
top defect), then a 10 s cinematic of the first-light beat — the
presentation's closing shot.
