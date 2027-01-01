# No Origin — the fractal world atlas

**The world at every zoom.** Level 0 is one sentence; level 4 is a place card
with one specific detail and one secret. The data lives in
`game/content/world_atlas.blood` (ZONES, PLACES) with
`game/content/grammar.blood` (DEPTH_TIERS, CODEX_TRACKS); this doc is the
readable map. Every place card adds one thing its zone does not already say —
a card that repeats its zone is a bug, not a description.

Narrative premise, cast and endings: [STORY.md](STORY.md). Rules of voice:
[RND.md](RND.md) §1, §4.

---

## Level 0 — the world in one sentence

**The Ebblands:** one vale, one hill, and the edges of the map the jam will
not fill — a country where the language that held things in place went
unused, and the water followed.

## Level 1 — the regions

```text
                     THE WINTER LINE (north)
                     "the cold holds hardest here,
                      because someone held it"
                            │
   THE CHALK REACH ─────────┼──────────── REEDWATER
   (west) downland, sheep,  │            (east) flooded fen,
   standing stones with     │            eel traps, villages
   half-spoken words        │            on mounds
                            │
        ══════════════ THE EBBLANDS VALE ══════════════
                            │
              ┌─────────────┴─────────────┐
              │                           │
        EMBERHOLLOW                  WARDEN HILL
        (the village)                (the hill the chapel
                                      sits under; named
                                      after it, not the
                                      other way round)
                                            │
                                            ▼
                                      THE UNDERCHAPEL
                                      (the drowned chapel:
                                      narthex → nave →
                                      vault/vestry/shrine →
                                      sanctum)
```

| Zone | Depth | Parent | What it is |
|---|---|---|---|
| `zone.ebblands` | 0 | — | The world slice. The name is a tide, not a metaphor. |
| `zone.emberhollow` | 1 | ebblands | The village: a place the player wants to preserve. |
| `zone.warden_hill` | 1 | ebblands | The capel gate, the pilgrim stair, the hole in the hill road. |
| `zone.reedwater` | 1 | ebblands | Future zone: the vale's neighbours, cheese and warnings. |
| `zone.chalk_reach` | 1 | ebblands | Future zone: an older copy of the village ledger. |
| `zone.winter_line` | 1 | ebblands | Future zone: rime country; the rimecap economy starts here. |

## Level 2 — the zones inside each region

- **Emberhollow** → `hearth` (the hearth green), `row` (lantern row and the
  hill road), `works` (the workshop and practice yard).
- **Warden Hill** → `gate` (the capel gate and pilgrim stair).
- **The Underchapel** → `narthex`, `nave`, `vault` (root vault), `vestry`
  (sunken vestry), `shrine` (shrine pool), `sanctum` (the cantor's sanctum).

The Underchapel is a church over a shrine over something older: three glyph
scripts, three eras. **Depth is vocabulary** — what answers at each stratum
is in DEPTH_TIERS:

| Tier | Stratum | Rooms | Words that answer | Lantern drain | What it implies |
|---|---|---|---|---|---|
| 1 | the shallow dark | narthex, combat cell | HOLD, STAY, ASH, STILL | 4/room | the chapel predates the village |
| 2 | the held dark | root vault, treasure hollow, shrine | WAIT, BLOOM, ONWARD, FAR | 8/room | other blank arrivals came before |
| 3 | the speaking dark | the cantor's sanctum | VEIL, HUSH, the courier's name | 14/room | the depth-curse is a name being kept |

## Level 3–4 — the place cards

Twenty-one places. Each card: **detail** (the one specific thing), **secret**
(the one secret), **hooks** (what the systems read). Full data in
`PLACES`; here are the cards that carry the game:

### Emberhollow

- **The great brazier** — *detail:* the old fire's soot-ring is still bright
  where the ward was last renewed; the ring is the ledger's oldest mark.
  *secret:* stage-one light is visible from Reedwater on a clear night.
- **Maren's hearth and workshop** — *detail:* the ward-renewal ledger,
  twenty winters of marks, no paid-in-full column. *secret:* her mentor's
  mark is on the arch's list, not the ledger's; she counts the arch instead.
- **The well green** — *detail:* bricked over since the Slipping; the bricks
  are laid in a held pattern, and the pattern is a word. *secret:* dig it and
  the old riverbed answers. *complaint:* "the well was fine in my
  grandmother's day." It was. That is the point.
- **The wayside arch** — *detail:* three glyph scripts in one held sentence;
  the oldest is not the chapel's. *secret:* the ward shard fits the arch's
  third socket; the arch has been waiting for its own word.
- **Lantern row** — *detail:* every lantern re-oiled the night before a run;
  the oil is measured, not poured. *secret:* Pell counts them; the count is
  never wrong.
- **The practice dummy** — *detail:* straw and a cracked helm with a
  cantor-script mark inside. *secret:* the helm was the arch-keeper's; the
  dummy teaches the first word because the keeper chose it to.
- **The forge** — *detail:* the forge burns banked coals from the brazier —
  ward-heat, and it smokes the west door. *secret:* blueprints need a mark
  from below; Maren can read them, she cannot guess them.

### Warden Hill

- **The capel gate** — *detail:* the lintel carries a held sentence no one
  reads: STAY, in the chapel's own script. *secret:* read it aloud with a
  rime ward and the inner way opens.
- **The pilgrim stair** — *detail:* floods at spring tide; the hand-rail
  stumps are worn smooth on one side, from being held. *secret:* the flooded
  step hides the STAY fragment and the long-wick mark; both are patient.

### The Underchapel

- **The chapel threshold** — *detail:* the door is gone; the frame is a held
  sentence with the held part missing. *secret:* the cantor trims the water
  at the threshold every night; the trim-marks are a ledger too.
- **The glyph wall** (narthex) — *detail:* ochre glyphs under damp; the
  second line only shows in a kept dark. *secret:* the shadow ward reads it;
  the veil word was written here first.
- **The flooded nave pool** — *detail:* the pool's marks are socket guides;
  the rime ward fits them exactly, because the pool was built around the
  word. *secret:* freeze it and the altar stair is walkable; the STAY
  fragment sits where the water is shallowest.
- **The drowned altar** — *detail:* the altar cloth is still folded; folding
  is a holding, and someone folded it recently. *secret:* the cantor's seat
  is under the water, not behind it.
- **The root vault spore beds** — *detail:* the beds regrow within a season
  if two puffs are left; harvest one and the bed forgets you. *secret:* the
  BLOOM word grows here, where the holding is thickest in the shallow dark.
- **The sunken vestry chest** — *detail:* the lock is a ward socket, not a
  keyhole; it was opened by answering, never by forcing. *secret:* opening
  it teaches the WAIT word and the emberheart mark.
- **The shrine pool** — *detail:* oil floats on the water in letters; the
  letters are the shrine's last inscription, still legible. *secret:* the
  ONWARD word is here; the shrine is the bank-or-descend moment.
- **The cantor's sanctum** — *detail:* the water stands in the shape of a
  choir; the shape does not ripple, and the cantor conducts it. *secret:*
  the verses are questions; answer with wards and the fight changes shape.
- **The seal stone** — *detail:* the stone is warm. Not sun-warm — there is
  no sun here. Kept-warm. *secret:* it is the courier's own name.

### Beyond the jam's edge (future zones)

- **The mound villages** (Reedwater) — eel traps on a smuggler's tide-road;
  they know the brazier's stage-one light by heart.
- **The half-spoken stones** (Chalk Reach) — the shepherds read them as
  weather; the words are an older copy of the ledger.
- **The held cold** (Winter Line) — the cold holds hardest here because
  someone held it; the rimecap economy starts on this ridge.

## The journal's four tracks (fractal memory)

Fragments arrive out of order; some disagree on purpose; no source
arbitrates. (STORY.md §6.)

1. `track.memory` — The Courier's memory: the seal, the lantern's word, the arch.
2. `track.chapel` — The Chapel's origin: the glyph wall, the three scripts, the cantor.
3. `track.ledger` — The Village's ledger: ward renewals, Maren's mentor, the Hollow Courier.
4. `track.field` — Field notes: materials, traits, reactions, bestiary — the player's own dictionary.

## Fractal discipline (the rule the tests enforce)

- Every zone names its parent; depth = parent depth + 1; exactly one top.
- Every place names its zone and carries detail + secret + ≥1 hook.
- Every hook resolves against another table (characters, rooms, items,
  actions, recipes, forges, loot, stations, discoveries, beats, places,
  zones, resources, tracks, enemies).
- Every depth-2 zone carries at least one place card.
- A card never repeats its zone; it adds one specific thing.
