# No Origin | Sound palette 01

**251 playable procedural sound effects, 89 named cue types.** Made specifically as a palette for No Origin's initial game-feel lab, not a final sound-design pass. No music, recorded dialogue, copied game sounds or samples. All source layers were rendered natively in Blood Sound v0.2.0 (commit 930dbf1542c5fe4393a8729065f6dc88f4e59bcc, Blood 0.0.29), then layered, filtered, resampled, gain-staged and exported with Python/NumPy/SciPy. The same source, variants and seeds are provided under source/.

## Contents
- **Movement**: 54 effects. Eight boot surfaces; heavier run variants on five; dodge, soft/heavy landings, cloak and equipment.
- **Combat**: 66 effects. Staff/blade swings, physical contacts by material, parry/block/break, bow, weapon handling, telegraphs, hit/death/pounce and one deliberately fictional creature rasp.
- **Magic**: 57 effects. Cinder, Rime/frost, Spore and Shadow families; charge, release and impact distinctly timed. Ward, aura, heal, fizzle, learn.
- **World**: 43 effects. Gathering, pickups, doors/chests, forge, torch, pottery, water and two synthesized bird calls.
- **UI**: 24 effects. Select/confirm/cancel, invalid, spell slot, inventory, journal, quest.
- **Ambience**: 7 exact PCM stereo cyclic beds (wind, crypt air, hearth, torch, stream, night insects, rain).
- **manifest.json**: filenames, cue IDs, event mapping, variants, gain measurements, durations, SHA256, loops and each source layer's preset/parameters. 
- **source/**: reproducible raw Blood generator, raw parameter manifest, mixing and preview scripts, rebuild instructions and upstream MIT license/notices.

Open **NoOrigin-sound-lab.html** (separate self-contained file) in Chrome/Safari, then click each variant, compare by category/search, audition overlapping cues and use Stop all. Preview level-match helps compare character rather than intended in-game loudness. One-shot previews are MP3 for compactness; use the WAV pack for actual game integration. **NoOrigin-combat-audition.mp3** is a 32-second layered mock gameplay sequence, not actual captured gameplay.

## Recommended first integration into Bones

Use pre-baked files, not a live Blood Sound dependency: Bones v0.11.0 pins Blood 0.0.28 while this renderer pins 0.0.29. First prove the pinned Bones mixer loads/decodes the chosen WAV files from its actual asset path and tests the packaged web build. Do not assume an API without checking source. For mono cues, spatialize at world XY/XZ position with instance attenuation; ambience stereo 2D or looped emitters as appropriate. Keep existing sound assets until explicitly replaced.

Start with 15–25 selected cues, not all 251 files. Map every cue to authoritative simulation events, not a rendering callback or frame timer. Use variant rotation (avoid consecutive identical seed), mild pitch variance ±3% and gain variance ±1dB if desired. Do not play sword contact when a swing misses, or release when cast fails; footstep on planted foot contact; ward only on successful spawn; pickup after inventory transaction. For menus, use UI bus, non-spatial, one cue per accepted interaction. For event metadata see manifest.json.

Suggested initial palette: stone/gravel/grass footstep, dodge, staff_swing_light, strike_bone, strike_armor, parry, enemy_windup, enemy_death, player_hurt, cinder_charge/release/impact, frost_charge/release/impact, frost_ward, gather_herb, pickup_item, craft_complete, door_open_wood, gate_stone, select/confirm, crypt_draft, hearth. Playtest before adding variants not heard in-game.

Initial mixer gain: SFX bus unity or lower; preserve headroom (master sample peak < -1 dBFS); UI -3 to -6dB relative to SFX, ambience −6 to −12dB if distracting. Actual files are not equal-loudness normalized: impacts are louder than footsteps/menu touches intentionally. Loop files have start=0/end=frame count; use PCM exact loop boundaries, not MP3 loops. Fade in/out bed over 0.3–0.8s on room change. Stop on pause/tab blur as appropriate. Limit simultaneous footsteps, voice counts per event, and keep spatial cues mono. No music included.

## Recreate or iterate

On Mac install/use Blood 0.0.29, Xcode command-line tools/clang, Python 3 with numpy/scipy, FFmpeg, git. Keep this offline sound tool independent of the game's compiler. Run:
```sh
cd source
BLOOD_BIN=/absolute/path/to/blood ./rebuild.sh /tmp/noorigin-sfx-rebuild
```
Without BLOOD_BIN, uses PATH. Engine checkout is pinned and verified; generated raw Blood file is copied to a fresh engine checkout examples/sfx directory. Build is native and uses no network beyond dependency checkout/toolchain preparation. Edit prepare.py to add new physical model presets/seed parameters, then mix.py for game events/layer timing, filters and gain. Re-run full build, renders and preview. Raw layers are reproducible; not distributed separately to keep bundle small. Pin exact compiler for best bitwise reproducibility; different OS/compiler/DSP paths may change the final bytes.

All files analyzed for valid PCM, per-file gain, duration, clipping and loop seam; audition remains subjective. Not recorded foley, not a promise of photo-realism. Engine original synthesizer MIT terms included for source redistributions; no custom project license imposed here. See upstream notices for Blood Sound.
