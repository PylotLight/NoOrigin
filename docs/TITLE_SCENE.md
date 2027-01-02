# Live title scene

No Origin's front page is a separate real-time vignette at the wayside arch,
using the game's actual Bones renderer, Blood simulation, imported GLB courier
and authored prop recipes. It is not a paused Ward court, a video, or a
static render. Its held lantern and the nearby lit brazier offer a contrast
to the cold brazier mentioned in STORY.md. It reveals the world without
telling the courier's origin.

- **Begin / Settings:** Bones native, touch and gamepad focus widgets, with
  the ordinary settings page including graphics, brightness, sound, controls
  and accessibility. No long gameplay/debug footer, FPS banner, training
  enemies or interaction labels in the title.
- **World:** `wayside_title.scene`, reused original threshold/braziers/ward
  and foliage props, flagstone road, cool distant silhouettes, a lantern in
  the courier's posed hand and one shadowed warm brazier. The shared
  `beacon_flame.vfx` remains a real looping particle effect (embers, flame
  and smoke), not a static glowing bulb. Existing authored village breeze
  loops with the normal ambience/master volume settings. No new baked
  probes were manufactured.
- **Camera:** landscape composition puts the old arch and courier to the
  right of the selection panel; portrait recentres the scene. A bounded
  20-second drift is frozen when reduced motion is enabled.
- **Ownership:** a separate `kit.Level`, actor and bounded 60Hz visual clock.
  Title never calls gameplay's `Kit.tick` or `Game.step`; inventory, quests,
  lantern depletion, enemies, hits, queued actions and route are not advanced.
  Scene vegetation banks are swapped rather than copied or dropped.
  Leaving title clears title particle instances, restores prior vegetation,
  then rebinds weather, water, GI and VFX ground for the next active scene.
  The kit's input transition marks the menu keys/click stale until release,
  so pressing Begin cannot also swing or descend.
- **Scope:** this is presentation and title lifecycle, not a save/continue
  implementation or the complete narrative opening. An ordinary Begin now
  opens the playable Orravel surface; the story and quest steps are still planned.

## Testing

```sh
sh tools/court.sh check
sh tools/court.sh play
NOORIGIN_COURT=1 sh tools/court.sh play # previous training arena after Begin
KIT_MENU=title BONES_HEADLESS=1 BONES_DRAW=1 BONES_SIZE=640x360 BONES_FRAMES=24 \
  BONES_SHOT=/tmp/no-origin-title.png sh tools/court.sh play
```

Use the replay `tests/title_to_play.txt` with `NOORIGIN_COURT=1` to verify a real Enter at the title
does not activate any held gameplay action. `tests/title_settings.txt`
exercises keyboard Tab focus, Settings, Escape back to the title.
`tests/title_roundtrip.txt` starts, pauses, chooses Quit, returns to the title, and starts again. Manually
verify click/tap and a real gamepad on the target machine. Compare landscape,
portrait, high contrast, scaled text and reduced motion. Pause and return
to title after a descent; there must not be the old level's vegetation,
particles, ambient sound or GI in the vignette.

The native unit tests check layout at 1280×720, 640×360, and 390×844, camera
continuity and reduced motion, stage selection routing and the real scene
parser. Actual native Linux software Vulkan captures and scripted input
replays are a separate integration gate; Mac Metal and browser-device
visual performance remain target-machine checks.

![Actual standalone native title capture](renders/live-title-smoke.png)

The standalone title implementation rendered this 640×360, 24-frame Linux software Vulkan capture before integration with the separate night-shader and village patches. It shows the real engine's menu, posed character, lantern and live fire. The integrated binary then ran real keyboard replays for Begin → Orravel (round ticks 0 on exit), Settings → back, and Begin → pause → Quit → title → Begin. Revisited title and village levels retained their geometry (zero rebuilt things). No Mac visual-performance or hardware WebGPU claim.
