# No Origin — art bible (v1)

**Companion to [ROADMAP.md](ROADMAP.md) §6 and [CONTENT.md](CONTENT.md).**
Status: **v1** — palette locked (roles below are rules, not a mood board); the
eight No Origin material recipes are authored under
`game/no_origin/assets/materials/`, wired into the court and the four crypt
rooms, and compile-gated by a test (`mat.compile` on every recipe, every
wired scene parsed). Contact-sheet captures still await E02 hardware frames.
Every colour below is either already live in `game/no_origin/assets/` or
authored here as a token; nothing is copied from reference games.

Direction in one line: **illustrated dark fantasy** — cel shading with smooth,
painted forms; warm sanctuary against cool dungeon; strong silhouettes that
read at 7–10 % of viewport height; anime-like expressiveness without pixel art.

---

## 1. Palette sheet

### Live tokens (already in the court scene)

| Token | Hex | Where |
|---|---|---|
| Hero hair | `#f5e8da` | cast figure `hair style=bob` |
| Hero scarf | `#cc3731` | cast figure `scarf size=1.2` |
| Lantern gold | `#ffbf58` | hand lantern glow |
| Lantern light | `(5.5, 2.3, 0.55)` ×2.5 m | point light at hero |
| Night mantle | `#303046`, trim `#ce9460` | cloak equip (`item.night_mantle`) |
| Beacon flame | `#ff9c40` | court beacon prefabs |
| Sun | `#ffdfb4` | scene sun, azimuth 128, height 36 |
| Sky | zenith `#344362`, horizon `#778ba7`, ground `#383144` | scene sky |
| Hillside | `#364c46` / `#263d46` | terrain |
| Hit flash | `(2.0, 1.0, 0.25)` | impact light |

### Authored tokens (this document)

| Token | Hex | Use |
|---|---|---|
| Cinder | `#ff8a3d` | fire VFX/HUD (matches `essence.cinder`) |
| Rime | `#8fd8e8` | frost VFX/HUD (`essence.rime`) |
| Spore | `#a8d878` | growth VFX/HUD (`essence.spore`) |
| Village wood | `#6b4a33` / dark `#4a3222` | crooked timber, doors, beams |
| Village cobble | `#8a7a66` / rim `#5f5346` | worn lanes, dirt edges |
| Moss accent | `#7a8f5a` | grass clumps, seam blending |
| Crypt stone | `#3d4a56` / deep `#2a3440` | layered slate, vaults |
| Crypt bioluminescence | `#57c8b4` | roots, pools, glyphs in the dark |
| Glyph ochre | `#c9a35c` | old_magic writing, seals |
| UI panel | deep slate `#232a33` | HUD panels |
| UI text | warm ivory `#f2e9d8` | all body text (roadmap §10) |

Contrast rules: warm dark outlines on hero and foreground; coloured shadows
in the crypt (fewer black edges); dark areas stay readable at default
brightness; element colour always paired with a symbol, never colour alone.

## 2. Shading, outline and camera rules

- **Cel bands:** 2–3 light bands, thresholds ≈ 0.35 and 0.70 with a small
  smoothstep width; art-directed ambient floor; specular highlight controlled.
  Quantise materials, not the whole final image.
- **Outline:** thin inverted hull or depth/normal edge, ~1–2 px at 1080p,
  dark warm colour on hero/foreground; depth discontinuity, not luminance
  (no outlining stone grain). No outlines on UI. The court already runs
  `hero.look.behind = .Outline` — validate it at game camera before
  promising it everywhere.
- **Light:** one dominant sun + selected torch lights; ≤ 8 dynamic lights,
  ≤ 2 shadow casters first; emissive cores with smooth flicker on torches.
- **Camera:** fixed iso yaw ~45°, pitch −32°..−60° band, hero ≈ 7–10 % of
  viewport height; occluder fade for roofs/walls with hysteresis; cutaway
  authored where possible.
- **Water:** stylised narrow highlight + scrolling pattern; foam edge at
  ground contact; ice changes texture/colour/collision from sim state only.
- **Fog:** `fog 0.012` in the court is the starting exposure baseline;
  atmosphere fog and game darkness are separate systems.

## 3. Material library (engine donors → No Origin use)

The pinned Bones engine ships `library/materials` (70 procedural `.mat`
shaders), `library/models` and `library/effects`. Donors are starting points
for shape and shader structure; No Origin re-tints and re-recipes everything
into its own palette. Licence check before shipping any donor geometry.

| Engine donor | No Origin use | Verdict |
|---|---|---|
| `dungeon_floor.mat`, `dungeon_wall.mat` | crypt slate base | **donor** — re-tint to crypt stone tokens |
| `ivy_wall.mat` | roots-through-stone walls | **donor** — re-tint, thin the ivy |
| `frozen_tundra.mat` | rime-ward ice / frozen pool | **donor** |
| `river_pebbles.mat`, `red_gravel.mat` | lane cobble variants | **donor** — re-tint warm |
| `adobe_wall.mat`, `stucco_wall.mat` | village plaster | **donor** — shader structure is the model |
| `log_wall.mat`, `oak_panels.mat`, `cedar_shingles.mat`, `straw_thatch.mat` | village timber/roofs | **donor** |
| `stained_glass.mat` | chapel windows, glyph seal | **donor** |
| `autumn_leaves.mat`, `flower_meadow.mat`, `wheat_field.mat` | foliage/ground cover | **donor** — re-tint to moss accent |
| `canvas_cloth.mat`, `patchwork_quilt.mat` | hanging cloth, signs, the mantle | **donor** |
| `gold_leaf.mat`, `verdigris_bronze.mat`, `riveted_iron.mat` | ward metal, seals, staff furniture | **donor** |
| `parchment.mat` | journal, blueprints, inscriptions | **donor** |
| Models: `gravestone`, `chest`, `crate`, `barrel`, `fence`, `bench`, `street_lamp`, `wall_torch`, `well`, `boulders`, `tree_stump`, `scarecrow` | clutter and prop donors | **shape donors** — re-sculpt/re-texture for silhouette |
| Effects: `ember_drift`, `frost_burst`, `fire_ring`, `hit_impact`, `pickup_glint`, `landing_dust`, `candle_flame`, `wall_torch_fire`, `spirit_fire`, `summoning_circle`, `stone_shatter`, `wood_chips`, `snow_step`, `steam_vent` | VFX recipe donors (F01) | **recipe donors** — re-colour to essence tokens, re-time to action timelines |

### No Origin material recipes (`.mat`, authored in v1)

Each is a small procedural shader file in the `library/materials` style
(`about`/height/noise/ramp lines), under `game/no_origin/assets/materials/`.
The test compiles every recipe and parses every wired scene, so a bad line
fails in the suite, not in play.

- [x] `cobble_lane.mat` — irregular worn cobbles, dirt rims, moss seams — **wired:** court terrace, narthex + combat_cell floors (the lane continues under the threshold)
- [x] `mossy_stone.mat` — crypt stone with moss accent (village↔crypt bridge) — **wired:** root_vault floor
- [x] `carved_glyph.mat` — chapel stone with old_magic writing (ochre, emissive-when-lit) — **wired:** narthex glyph wall
- [x] `root_wood.mat` — roots through floor, wet dark wood — **wired:** root_vault stock seams
- [x] `frozen_pool.mat` — shallow water → ice transition surface — **wired:** cantor sanctum floor (the water the cantor conducts)
- [x] `spore_bed.mat` — luminous regrowing bed, gentle pulse — **wired:** root_vault spore beds
- [x] `lantern_glass.mat` — emissive core + smooth flicker base — authored; wires to the hero's lantern on the E02 character pass
- [x] `hearth_ember.mat` — ward-stage 1+ brazier coals — **wired:** the court beacon braziers

### Material doctrine (v1)

- **Wear where physics puts it:** moss grows in joints, cracks and low
  ground (`1-height` masks); ash sits high, coals glow in the cells; ice
  edges follow the worley seam. No random grunge.
- **Value floor:** no dark mass falls to black — the deepest slate
  (`#2a3440`), wet wood (`#2e2118`) and water (`#2a3a44`) all carry hue;
  crypt shadows stay chromatic, as §1's contrast rules demand.
- **Roughness bands per family:** ground 0.62–0.9, carved stone 0.55–0.75,
  ice 0.25–0.55, glass 0.15 — bands, not values, so one material reads as
  one material at every light.
- **One recipe per family, re-tinted to palette tokens:** every colour in a
  recipe is a token from §1 or an essence colour from the tables; a recipe
  never introduces a hue the palette does not own.

## 4. Asset families and budgets (roadmap §6, measured goals)

| Family | Phase 1 set | Budget | Status |
|---|---|---|---|
| Architecture | 2 house silhouettes, forge, gate, 2 arch pieces, beams, fence | props 100–2k tris each | `todo` — court scene props (arch, wall, lintel, lamp, tree) are the first set |
| Terrain | continuous meadow/rock, path segments, crypt wall/floor set | ≤ 150k visible tris total | `partial` — `hill` terrain + `paving` exist; crypt set todo |
| Clutter | ~6 plants/trees, crates/barrel, lantern, bench, rubble, roots | instancing masks | `partial` — tree ring + beacons exist; rest todo |
| Characters | courier (live), Maren, Pell, 4 enemies | hero 8–30k, enemies 3–15k tris | `partial` — Ash GLB live at 13,512 triangles plus 796 for the mantle. Goblin uses a Bones recipe. Remaining characters pending. |
| Magic | 5 VFX recipes (cinder, frost, ward, hit, pickup) | pooled 500–1000 particles | `todo` — donors mapped above |
| UI | health/focus/stamina/lantern/supplies icons, essence/form/modifier glyphs, inventory | cohesive line weight, ivory-on-slate | `todo` |

Capture discipline: every asset is judged in a **lit village + dark crypt
contact sheet at the intended camera**, never in isolation. Reject anything
visually incompatible even if its solo render is excellent.

## 5. Open art work (ordered)

1. **G01:** day vs dark comparison of hero + stone/wood/foliage under the
   fixed camera; 2–3 band treatments; pick one (needs E02 hardware frames).
2. **G02:** occlusion fade + roof cutaway test on the court scene.
3. ~~Author the eight `.mat` recipes above; re-tint the donor materials.~~
   **Done in v1** — authored, wired and compile-gated; the donor re-tints
   follow the contact sheets.
4. **F01:** VFX recipe pass from effect donors, timed to `ActionDef`
   telegraph fields; original SFX per surface (cloth/stone/grass/water).
5. Character silhouettes for Maren, Pell and the four enemies (rig variants
   of the guardian/stock families, distinct telegraphs).
6. UI icon set + journal/spellbook styling (S01b/U01).
