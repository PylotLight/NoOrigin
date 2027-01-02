# R&D notes — avoiding the generic

Research pass for the content build-out (2 Jan 2027, overnight). Four pillars,
each with the rule we actually applied. Sources at the bottom.

## 1. Anti-slop writing

**The test that matters:** *could this sentence appear in any novel?* If yes,
cut it or replace it with a detail only this world could contain. Second test:
*can you draw it?* "The weight of unspoken words" can't be drawn; "two people
not looking at each other while a beetle crosses the floor" can.

Banned by default (clusters are the tell, not single hits): delve, tapestry,
testament, realm, palpable, vibrant, symphony, beacon, labyrinthine, ethereal,
myriad, whispering/echoes (figurative), "a wave of", "something shifted",
"the air crackled", "hung in the air", "couldn't help but", "in that moment".

Sentence-shape tells: the rule of three in every description; "not X, but Y"
corrections nobody asked for; em-dash asides three per paragraph; a closing
summary line that restates the paragraph; emotion named instead of shown.

Story habits no word-search finds:
- Settings with no inconvenience — every place gets one thing a regular would
  complain about (the hearth smokes the west door; the well green's well is
  bricked over; the pilgrim stair floods at spring tide).
- Everyone speaks equally well — each character gets a verbal tic AND one
  thing they avoid saying (Maren never says "down"; Pell says "properly").
- Conflict dissolving in one honest talk — our beats end on an action, not a
  realisation.
- Plots arriving where expected — when a turn feels inevitable, refuse the
  three likeliest next events and write the fourth.

**Applied:** place cards carry one specific detail + one complaint + one
secret each; dialogue lines are short and committed; no narration word in the
banned list survives a grep pass.

## 2. Magic is a language (Game Magic; Le Guin's Earthsea)

- "Magic is language: vocabulary and grammar." Our grammar: **essence** (what
  the word is about — the verb root), **form** (how the word lands — its
  case), **modifier** (how long/far it holds — the adverb). Casting is
  speaking a sentence, and the grimoire is a recovered dictionary.
- "Magical language is coextensive with its world: for every utterance
  possible in the language, there is an aspect of the world the utterance can
  describe and command." → every spell must answer a question the world asks
  (what burns? what holds? what returns? what hides?). No spell for its own sake.
- Runes/glyphs are ideographic: symbols for ideas, not sounds. → rune
  fragments are *letters of the old tongue*, found, not bought.
- D&D's truename lesson: nouns are one-to-one, **verbs are one-to-many** —
  make the verbs (essences) the rare, powerful part; forms and modifiers are
  grammar the player learns once and reuses.
- "To light a candle is to cast a shadow" (Le Guin, *A Wizard of Earthsea*) —
  balance and side effects are built into the magic, not patched on. → every
  cast carries a `REACTION` side effect; the shadow essence is literal about it.
- Reduce the gap of player performance: the player learns the grammar while
  the courier learns words. Journal = the player's own dictionary.

## 3. Systemic play and unintended effects (immersive sims; Noita)

- Emergence = simple rules interacting, not scripted cases. Consistent rules
  beat many special cases: our `REACTIONS` table is (trigger, state) → result,
  never "in room 7 the moss does X".
- Generic stimuli (Dishonored's fire arrow → any guard catches fire): our
  traits are the stimuli. `combustible` doesn't know what lit it; `damp`
  doesn't know what quenched it. Spells output stimuli; materials listen.
- More verbs that act on many objects: every spell works on terrain, enemies
  AND objects (burn web / burn latch / burn foe). Dodge, gather, carry, light,
  inscribe — the verb set stays small and cross-cutting.
- Affordances + signifiers: a combustible surface *looks* brittle and dry;
  a ward slot *looks* carved. Telegraphs are shape + pose, never colour alone.
- Non-lethal and off-beat solutions count: lure the burrower with spore-light
  instead of burning it; freeze the pool instead of fighting across it; answer
  the cantor's verse with a ward instead of a staff.
- Noita's lesson: tune the base systems before trusting emergence — our
  reactions table is small (12) and every entry is tested.

## 4. Worldbuilding that isn't generic fantasy (secondary belief)

- **Bend 3–5 interlocking axes, not a pile of lore.** Our five axes, each
  constraining the others:
  1. *Language*: the old tongue ("the Holding") survives only where it was
     kept — deep places, choirs, inscriptions. Recovering words = magic.
  2. *Ecology/economy*: inscriptions consume named matter, so the same root
     feeds spells, food, fuel, forge and ward. Scarcity is theological.
  3. *Time*: the Slipping is ongoing — wards slip, the chapel keeps drowning,
     lanterns need oil. Deep time: Nereth is a church over a shrine
     over something older (three glyph scripts, three eras).
  4. *The courier trade*: knowledge travels on foot; the village lives by
     runners. The profession IS the game loop.
  5. *Death*: words are carried in the head, supplies in the pack. Death keeps
     one and loses the other — a policy that is also a belief.
- Open with a concrete loss caused by the rules, not a lecture: the village
  opens with a cold brazier, not a tutorial about linguistics.
- Diagnostic per scene/zone: *what did this character give up because of how
  this world works?* (Maren gave up going down herself; Pell gave up the
  arch's cleaning round; the cantor gave up his name.)
- **Naming consistency**: real languages share roots. Our place names follow the invented-world vocabulary (Auvren, Orravel, Vessan, Nereth, Ossair, Rellun, Serev; see `WORLD_NAMES.md`) with the old tongue's words short and soft (wick, hold, ebb, veil, stay). No Zarkon next to Pleasantville.
- **Deep time / ancient scars**: every ruin sits on an older ruin; roads are
  paved over; old warnings are recalled as weather ("ebb winds").
- **Plausible everyday ecology**: where does the food come from (the green,
  the press, broth from emberroot), who heats the houses (the hearth, the
  ward's waste heat), why is the chapel on that hill (it predates the hill's
  name — the hill is named after *it*, not the other way round).
- Iceberg theory: place cards carry one detail each; most of the Holding stays
  under water.

## 5. Progressive fantasy — legible growth, purposeful worlds

Two readings of "progressive fantasy", both useful here:

- **Progression fantasy (Rowe/Wight):** advancement is *systematized and
  highly legible*. The genre test — "could the Book 3 protagonist beat the
  Book 1 one" — maps onto us as: a courier with the full grimoire must
  visibly handle the sanctum differently than one at the arch, and the
  player can always *say what they grew and why*. Our answer: the grimoire
  is the save file of understanding; every unlock traces to a thing found
  (rune fragment, observation site), never to a level number.
- **Progressive fantasy (Miéville/Atwood line):** fantasy that mingles real
  and unreal "to produce alternatives to the present, informed by the past,
  in order to witness new futures." Our premise is literally that: a world
  recovering its holding-language, where maintenance and naming are the
  heroic acts instead of conquest. The ward stages, the ledger and the
  rekindled hearth are the "new future" the mechanics witness.

Rule applied: every system must answer *what grew, why, and what it cost*
in one sentence a player could repeat. If it can't, it's a stat, not
progression.

## 6. The Fathom design set (reference vein, now cleared)

`~/Downloads/Personal/01..05_*.docx` — the pre-jam Fathom design docs. The
roadmap said "do not import pre-jam Fathom material without clearance";
the owner cleared them as *reference* on 2 Jan. What we take and what we
leave:

**Take (already shaping the content):**
- Amnesiac found with no origin; multiple in-world explanations stay
  plausible; the game never commits early (→ the Courier, the title's two
  meanings, the seal as the courier's own name).
- Three-phase arc: disorientation → accumulation → confrontation (→ our
  four beats map onto it: first_light wakes, quiet_arch + drowned_choir
  accumulate, homecoming confronts).
- Strata as narrative layers: depth correlates with revelation as directly
  as with mechanical unlocks (→ DEPTH_TIERS: each tier implies a piece of
  the mystery — the glyph wall predates the village, the vestry proves
  other arrivals came blank, the sanctum answers the courier's name).
- Guardians as narrative anchors: what a guardian protects is itself lore
  (→ the Grave Guardian "forgot what he kept"; his windup is long because
  the sentence he's mid-way through is long).
- TES-style lore: many partial, sometimes contradictory sources, no
  arbitration (→ place cards carry *secret* lines that can disagree; the
  journal keeps tracks, not answers).
- Discovery-driven delivery; diegetic "something changed" (→ ward stages
  are visible light, never a popup).
- Codex tracks (→ CODEX_TRACKS: the Courier's memory, the Chapel's
  origin, the Village's ledger, Field notes).
- Other delvers as a living, at-risk population (→ the Hollow Courier,
  encountered below; fate surfaces through Maren and Pell).
- Extraction decision with legible tension: "one more room probably has
  the shrine, but my light is at 20%" (→ lantern drain per depth tier;
  the shrine is the bank-or-descend moment).
- Magic bounded by inventory: casts consume carried reagents, so death
  threatens every playstyle equally (→ SpellDef cast costs).
- Death split: unbanked materials lost, understanding kept (→ our death
  policy, verbatim in spirit).

**Leave (jam scope):** town funding as a building economy (our ward stages
+ sanctuary upgrades cover it), relationship tiers (one ledger, kept by
Maren), full character creator (the Courier is designed; variants later),
extraction-as-shaft (our exit is the pilgrim stair and the lantern).

## 8. Game feel and readability (added 2 Jan, check-in run 1)

Survey + practitioner rules (arxiv "Designing Game Feel"; Swink's *Game Feel*
principles; GDKeys/Cobo telegraph guides; the impact-feedback study):

- **Response fuses with cause under ~100 ms**; protect the ~240 ms correction
  loop — hit-stop that eats input is a control bug, not juice. Ours: the
  action timeline commits at press; the buffer survives recovery (motion's
  6-tick buffer is exactly this rule).
- **Hit-stop 2–6 frames, scaled to strength, input buffered through it.**
  Ours: roadmap's local impact freeze (1–2 frames normal, 3–5 heavy) —
  candidate for an `hitstop: u32` field on ActionDef later.
- **Every telegraph is unique per attack and hints its follow-up**; the
  ground shape matches the hit's size; a clock/fill shows *when*; bigger
  hit, longer warning; dark edges keep it readable on any ground; colour
  never alone (shape carries it). Ours: one `telegraph` id per ActionDef,
  shape + pose, colourblind-safe by rule.
- **Preparation → confirmation → recovery**: each effect answers one
  question; decorative particles never apply damage (roadmap already: "no
  VFX should determine exact hit result").
- **Feedback is information first**; scale it to importance; quiet stretches
  are part of the design; effects must not hide the threat, and every heavy
  effect has a time limit and a reduce-motion setting (flash ≤ 3/s).
- **Layer channels that agree**: animation + particles + sound + camera
  saying the same thing about mass and material; two agreeing channels beat
  one strong one (muted audio must still work).

Applied: none of this is new data — it is the acceptance language for F01
and U02, and the reason ActionDef carries `telegraph`, iframe windows and
integer timelines instead of magic delays in animation code.

## 9. Research log (append per run)

Each overnight run adds one entry: topic → takeaway → what it changed or
validated. Keep entries short; the point is iteration, not bibliography.

| Date/run | Topic | Takeaway | Applied |
|---|---|---|---|
| 2 Jan, P0 | anti-slop, language magic, systemic design, secondary belief, progressive fantasy, Fathom set | see §§1–6 | premise, grammar v2, place-card rules, cast costs, codex tracks |
| 2 Jan, P0b | Bloodshot cinematics on this Mac (the branch attempt) | MetalRT path tracing renders the Weeping Gate and the village at 1280×720/192 spp in 3–7 s/frame; the branch's 219 s for four frames was Linux CPU. Cinematics are viable overnight here; the research's top defect (no authored anime lighting) is the next art gate, not the renderer. | PRESENTATION §10; six sample renders in `docs/renders/`; vendored Bloodshot fixed to the v0.1.2 pin |
| 2 Jan, run 1 | game feel and readability rules | §8: 100 ms fusion, 240 ms correction loop, hit-stop budgets, unique hinting telegraphs, information-first feedback, agreeing channels. | Acceptance language for F01/U02; validates ActionDef's telegraph + timeline fields; PRESENTATION action count fixed (16, was 15) |
| 2 Jan, run 2 | loot and reward design | Variable-ratio schedules keep the loop alive; **the tail is the problem, not the mean** (P95, not P50); bad-luck protection = bounded worst cases (hard pity / escalating odds / PRD for high-frequency); multi-rate reward cycles (minute / session / story); publish your rates — "a rate you would be embarrassed to publish is a rate worth revisiting"; variance in the junk tier is free flavour. | Our tables already are this shape: `guaranteed` = room-level hard pity (the essential is never behind a tail); weights = variance where it is flavour; `loot_stream` makes the promise replayable (seed in, pack out); weights visible in field notes = disclosure. New: `LootTable.stream` + `route_for_seed` + 1000-seed test. |
| 2 Jan, run 3 | inventory and slot design | Slot-based for action games with one legible constraint; **merge into existing stacks first**; pickup is partial and *never silent* (state what was accepted, leave the remainder in the world); atomic crafting/casting (check together, spend together, or nothing); **capacity is distribution, not count**; a stash loop with low friction keeps "carry everything just in case" from becoming the main loop; give every pebble a job or a sale path. | The `sim` pack: `add` returns units accepted (remainder stays, stated); `take_exact`/`craft`/`spend_cast` atomic; merge-first stacking; 7 tests for exactly these failure modes; village hearth/forge/ward named as the stash in CONTENT §4. |
| 2 Jan, run 4 | HUD and prompt design | The diegetic spectrum (non-diegetic / diegetic / spatial / meta) settles most interface arguments before they start; prompts live in three tiers — **persistent** (controls hints, early), **contextual** (markers/outlines only on what is in reach), **on-demand** (menus); transients run 2–4 s with hysteresis so nothing flickers at a boundary; prompts are verb-first; **consequence beats bar** — show the world answer, not a meter about it. | The court scene now runs all three tiers: the stock's marker appears only within 2.2 m (contextual), notices are 180–240-tick transients with caption precedence notice → grimoire → hint (persistent hints teach E/K/L), and the ward answers as a light that brightens with each stage instead of a stage bar (consequence beats bar). |
| 2 Jan, run 5 | reaction tables and multiplicative design | BotW's GDC formulation: **player actions × playfield × objects** — every element should carry as many links as possible; "development by addition" does not scale. A compact reaction table over a small dense basis gives O(n²) pairwise rules with multi-step chains emergent; the systemic architecture is **tagged objects plus global rules** — properties not scripts, interactions written once, applied to everything *including the player*. The failure mode is **too much consistency**: Noita's uncontrolled chains take agency away, so surprises must be legible and filed, not chaotic. SPO matrices (subject–predicate–object) give designers coverage feedback per predicate. | The resolver is this shape, validated: `sim.react` applies the table once (a global rule, not per-room scripts); rooms will declare condition tags (properties, not scripts); the pack is part of the web — "applied to everything including the player" is why `frost_oil` meets *carried* oil; the `surprise` flag is the anti-chaos shelf (9 of 13 rows are fileable under the journal's "again?"). New test fires all 13 rows on their own condition — full-table resolvability proven. Gap logged: reactions are single-step today; chains wait on room templates (L01). |
| 2 Jan, run 6 | diegetic lore delivery and the journal's voices | Lore books work by **brevity × quantity**, not length (a Skyrim book prints under a dozen pages; there are 301). The strongest delivery **mixes registers**: Skyrim's *diegetic, subjective* sources present the past as "uncertain, subject to debate, accessible only through varied and often irreconcilable perspectives," while Kingdom Come's *extradiegetic* Codex is "the voice of authority," framing lore as fact. The Witcher's failure mode: open a book and its content migrates to the glossary, leaving the physical book "meaningless doodles" — content severed from its material. A character journal (Ellie, TLOU2) is a *private epitext*, an interior monologue that extends the primary narrative. Dragon Age culminates book-UI by folding lore, inventory, map and journal into one book. | The four codex tracks are deliberately **four voices** — memory (private epitext), chapel (irreconcilable perspectives, "no source arbitrates"), ledger (the authoritative record, "no paid-in-full column"), field notes (the instrumental dictionary) — the mixed-register delivery the research praises. Generated pages dodge the Witcher drift: a spellbook page *is* its table row (grammar / word / meaning / reagents), so book and glossary can never split. Brevity × quantity holds: twelve short pages, four tracks. Gap logged: only `track.field` files entries today (knowledge → field notes is the one mapping the tables state); memory / chapel / ledger wait on fragments and beats. |
| 2 Jan, run 7 | room templates as systemic stages | BotW locates multiplicative gameplay in the **space between situations and goals**: a room is a situation offering a possibility space, the goal what the courier crosses it with — the 120 shrines are one small set of mechanisms rearranged, never one fixed puzzle per room (additive design does not scale). Quest-to-Dungeon turns narrative tasks into rooms: each task type (Gather / Fight / Boss …) has a **room template = core structure + task-specific features** (enemy counts, spawn locations), "template-based with controlled randomisation that preserves functional requirements." Dahlström's dungeon patterns name the **installation** — a prop that "allows actions when the player is next to it"; a room database gives each template its **characteristic facilities**. | Our seven room roles are QtD task types, and `sockets`/`enemy_slots`/`resource_slots` are the "task-specific features." The **condition tags are the rooms' characteristic facilities** — the glyph wall that teaches Rime, the spore bed that bursts — and now they have a name: installations that stage the reaction table. This run gave them bodies: four slice-room `.scene` stubs place each condition as a tagged entity, parsed clean by `Ground.open` and checked against `ROOM_CONDITIONS` and the REACTIONS vocabulary (a coverage test proves no condition is orphaned). Gap logged: stubs carry one carrier each; the generator (P01) scales contents to the enemy/resource slots the way a Fight room adapts its pillars. |
| 2 Jan, run 8 | menu and book screens: information design | **Menus interrupt play, so they afford the density a HUD never can** — but density still needs hierarchy: "a detailed description doesn't need the same prominence as a missing requirement." Empty states are never blank: they *say why and give the one action that fills them*. One focal point per screen; **menu depth is the enemy** — anything used every session sits at most one level deep; grid-plus-detail separates browsing from evaluating. Text is text, not part of a picture, so it scales, reflows and reads aloud; a painted page sets mood *under* live controls. Contrast ≥ 4.5:1 body, ≥ 3:1 large. | The spellbook and journal are exactly one level deep (open → read), and their density is fine because a window lays the round aside. Their empty states now carry the action: "Nothing inscribed. Gather an emberroot (E), then inscribe (K)" and "Inscribe a spell (K), and the field notes will fill." Hierarchy is real — each row's grammar or title is a `heading`, the details plain `text` — so a page reads at a glance instead of as a wall of equal weight. The screens are `ui.Shown` over sim's generated pages, so a page cannot drift from the tables, and the engine's own `u.check()` (layout + contrast sweep) is the gate the tests run. |
| 2 Jan, run 9 | progressive fantasy: the ladder and the "ding" | Serial progression keeps readers by **scheduled payoff, not a faster plot** — and the best "ding!" is never a number going up: it is *a new part of the system revealed*. Growth must solve a struggle the reader already watched ("show the obstacle before the reward"); costs stick — spent resources and burned bridges "are progression too, and they do not inflate"; the kinds of progress rotate (power, information, alliance, territory); and the ladder is a published commitment: break a stated limit without an in-story reason and "the ladder stops meaning anything." | The crypt walk is a ladder of system reveals: each staged room answers the one inscribed spell differently — the spore bed bursts, the frozen ground thaws, the narthex keeps its silence — so descending reveals facets of the grammar instead of stat gains, and the silence is data too (a room no row names simply does not answer). Obstacle-before-reward is already the quest beats' order (gather → inscribe → descend → answer), and growth is priced in the tables: `cast_item`/`cast_amount` spend the emberroot before the room hears it. Review gap logged: only Cinder answers so far — Rime, Spore and Shadow reactions (the ice patch, the moths, the hidden writing) wait on their own inscriptions, and the shrine's Linger blueprint is the next unlock. The walk's order is tested; the answers are the table's. |
| 2 Jan, run 10 | resource economies: sizes, clocks and refusals | **A resource is two numbers — a counter and a refresh interval — and "designers who publish a resource without also specifying the typical drain rate have described only half the machine."** Drains (light, rations) are boring to track unless they reset on *resupply*, not rest; uses (spells, dodges) become decisions when the refusal is visible; mid-cycle top-ups must change what you are willing to spend next, or they are noise; and "in a tight system, running dry forces you to improvise — in a lazy system, scarcity just freezes you out." | The balance sheet gives every pool both numbers, with units beside them: focus 30 at 2/s (a 10-price cast returns in five seconds), stamina 60 at 6/s (four committed dodges), lantern 100 drained 4/8/14 per watch by depth tier — and the clocks stay distinct: focus recovers by rest, the lantern by oil (25 a flask, auto-spent at the gutter so failure stays recoverable). Refusals are visible the way the engine docs want: `spend_focus` returns a bool and the court speaks the refused-cast line. Tests hold the commitments: mitigation floors at one, every action payable from the pools, the authored descent costs exactly 30. Gap logged: stamina's consumer — the dodge — is unwired input; the pool, the price and the recovery are proven, the dodge itself waits on the enemy pass. |
| 2 Jan, run 11 | worldbuilding: oppositions and a sensory grammar | **"Spaces can't really be places without them"** — Karnaca's sense of place is built from oppositions authored into the level design (up/down, organic/synthetic, empty/crowded, clean/dirty), mutually reinforcing so every district holds a strongly defined character; one guiding motif unifies the atmosphere, and "a hodgepodge of motifs trying to one-up another" spoils the mood; and meaning is invested by transformation — a space becomes a place when something in it is changed. | The donor pass gives the crypt a sensory grammar before it gives it effects: each essence and idea owns a sound family — cinder promises (`spell_fire`), cold words (`spell_ice`), hidden things revealed (`secret_found`), growth's answer (`slime_squish`, `bee_buzz`) — so a room is heard as much as seen, and every cue's `about` echoes its reaction's own table entry: one fractal across three files, held by the scene test. The rooms already carry oppositions in their templates — cracked/teaching, collapsed/fighting, rooted/growing, drowned/conducting — and the reactions transform them for good (the moss withers, the ice patch forms), which is the placemaking the research names. Gap logged: junction/treasure/shrine need their own opposition pair when they are stubbed; ambient emitters are the next sensory layer, after E02 qualifies the picture. |
| 2 Jan, run 13 | perceived detail: few triangles per detail | **"Low-poly does not mean few details; it means few triangles per detail"** — the blockiness was never the triangle count: bevelled edges catch the light, recessed joints cast small shadows, and on stone "the mortar line carries more information than anything else"; brick is regular and offset half a length per row while natural stone varies in size and shape, and even spacing reads as pattern, so randomness is the anti-blocky lever. Detail belongs in geometry and per-face tone, never in textures that promise what the polygons do not deliver. | The detail pass followed that bar: the paving became staggered slabs with per-slab tint (astra's rework, visible in the renders), the wall gained a recessed mortar bed, three staggered courses and per-block size variation, and the tree a dark inner crown behind a lighter outer one so the silhouette reads as one tree with depth in it. Three court renders at frames 90/252/432 archived beside the six studies — the first renders of the shipped game, at the player's camera, judged by eye. Gap logged: at the new 120 % camera default the tree ring sits outside the frame; the wide "Original" view still shows it, and pulling the ring inward or widening the default is the owner's call. |
| 2 Jan, run 12 | art direction: the bible as a contract | **"A palette without roles is a mood board; a palette with roles is a rule"** — the art bible is not a mood board but a contract that turns taste into rules: hue belongs to systems and jobs, wear is tied to exposure masks "so wear appears where physics would put it regardless of fidelity," and a style with no close-range answer "is a matte painting, not a game look." Lanternhold's version: *most of the richness comes from systems, not drawings — the asset set is small; the renderer makes it rich.* | The v1 bible locks the palette as roles and authors the eight `.mat` recipes against it: every colour in a recipe is a §1 token or an essence colour from the tables, never a new hue; wear sits where physics puts it — moss in the cobble joints and the stone's cracks and low ground (`1-height` masks), ash high with coals glowing in the cells, ice following the worley seam; roughness is banded per material family (ground 0.62–0.9, glass 0.15), not valued. No dark falls to black: the deepest slate, wet wood and water all carry hue, keeping §1's chromatic-shadow rule. The recipes compile-gate in the suite (`mat.compile` per recipe, every wired scene parsed) — the contract is testable, and the court, threshold rooms, vaults and sanctum already wear it. Gap logged: the donor re-tints and the contact-sheet captures wait on E02 frames, as every visual does. |

- NousResearch autonovel `ANTI-SLOP.md` / `voice.md` (banned-word tiers, smell
  test); bookh.io "AI clichés in fiction: a search-and-cut revision pass";
  fixyourfiction.com "AI slop phrases"; scrollnovels.com word/phrase lists.
- Steve Jackson & Shawna Penguin, *Game Magic: A Designer's Guide* —
  "magic is language", coextension, runes as ideograms, truename verbs-vs-nouns.
- Le Guin, *A Wizard of Earthsea* (true names, "to light a candle is to cast
  a shadow"); OUP Liverpool scholarship chapter on Earthsea's Rumpelstiltskin
  theory; DiVA thesis on magical language as speech acts.
- Theseus thesis "The design philosophy of immersive sims" (systemic design,
  Dishonored's general-purpose system, affordances/signifiers, emergence);
  UTS thesis "PCG for emergent gameplay" (stimuli approach, reducing
  constraints, Noita case).
- Asterism studio wiki "Secondary World" (axes that constrain each other,
  secondary belief, the loss-diagnostic); Tolkien "On Fairy-Stories"
  (subcreation); Scandrett's worldbuilding lessons (sound consistency, deep
  time, everyday ecology).
