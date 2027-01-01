# Overnight brief — the fractal build-out (2 Jan 2027)

**Owner's brief, verbatim in spirit:** build the world fractally — world map →
zones → areas/places, each level more detailed than the last — and the same
for items/materials. Build story, world design and gameplay overnight, with
variations inside the theme. The key mechanic is **magic as a learnable
language, not a skill tree**: dynamic interactions, physics, unintended
effects. Discover ingredients and rune fragments, combine essence × form ×
modifier; spells consume the same materials as food, equipment, lantern fuel
and sanctuary upgrades. Experiments reveal predictable interactions;
discoveries enter a permanent grimoire; death loses carried supplies, not
knowledge; the deeper you go, the more expressive the magic. Weapons get the
same find-materials-and-blueprints crafting. Research online to avoid AI
slop; do the R&D for a unique, creative world with lore and backgrounds.
**A presentation is expected by 10:30.**

## Where things live

| File | What |
|---|---|
| [RND.md](RND.md) | research pillars + the rules applied (anti-slop, language magic, systemic play, secondary belief) |
| [STORY.md](STORY.md) | the premise (the Holding and the Slipping), cast, arc, ending variations |
| [WORLD.md](WORLD.md) | the fractal atlas: world → regions → zones → places, with place cards |
| [CONTENT.md](CONTENT.md) | the data bible (§9 addendum covers the v2 grammar, grimoire, economy, variants) |
| [PRESENTATION.md](PRESENTATION.md) | **the 10:30 deliverable** — pitch, systems, story, variations, state of play |
| [CHECKLIST.md](CHECKLIST.md) | live status; update as items land |
| `game/content/` | the data: `world_atlas.blood`, `grammar.blood`, `economy.blood`, `variants.blood` + updates |

## Phase plan (each 30-min run takes the next unfinished item)

- **P0 foundations (done by 03:30):** RND, brief, STORY premise, grammar v2
  data (shadow/trap/chain, reactions, grimoire, rune fragments, depth
  tiers), atlas skeleton, economy, variants, tests green.
- **P1 atlas + grammar detail (03:30–05:30):** every zone and place gets its
  card (detail, complaint, secret, hooks); WORLD.md prose; reaction tuning;
  tests for hook resolution and fractal depth.
- **P2 story + variants (05:30–07:30):** character voice pass (each cast
  member: tic + avoided word); ending variations authored; three route
  variants with distinct rooms/loot/enemies, connectivity-tested; beat text
  rewritten to committed dialogue.
- **P3 presentation (07:30–09:30):** PRESENTATION.md assembled from the docs:
  pitch, grammar table with the owner's three example combos worked through,
  economy trade-off table, story arc, variations, atlas map, state of play
  (data / playable / planned), tonight's changelog, morning decisions.
- **P4 polish (09:30–10:30):** anti-slop grep pass over every doc; consistency
  check between docs and data; CHECKLIST final; morning summary posted.

## Standing rules for every run

1. Stay on `content/buildout`; commit small; keep `blood check` / `test` /
   `lint` green (content package + engine workspace via `tools/sync_engine.sh`).
2. Write in the RND.md voice: concrete over abstract, one surprising sentence
   per section, banned-word list clean, no closing summary lines.
3. Data before prose when they disagree: the Blood tables are the source of
   truth; docs describe them.
4. Fractal discipline: every level names its parent and its children; a place
   card never repeats its zone's description — it adds one specific thing.
5. The presentation is the deadline; if a phase slips, cut breadth, keep the
   10:30 doc coherent.
6. **Research + review, every run:** expand RND.md's research log with one
   new topic (rotate: progressive fantasy story writing, worldbuilding, game
   building and design ideas, rules, suggestions — web search or the Fathom
   doc set at `~/Downloads/Personal/01..05_*.docx`). Then review recently
   generated content against the new knowledge: consistent? sensible?
   interesting? unique? Fix what fails or log it in the check-in report.
   Variations and options are for the owner to review later; stay iterative.
7. **Bloodshot cinematics:** a new branch exists for cinematics with
   Bloodshot (find it: `git fetch origin && git branch -a`). Make an attempt
   or two to render locally; if it is too slow, leave it for later — but
   produce sample high-quality renders with assets if possible, and report
   timings in PRESENTATION §10.
