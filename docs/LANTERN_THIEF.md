# The lantern thief

Take the lantern trail from Orravel to the cave. Press **E** at the door, then **Enter** in the narthex. The thief waits between the pillars in the second room. A club hit costs up to six units of lantern light. Defeating him returns one flask of oil if the pack has room. The fight is optional, and Enter still continues the descent. The practice opponent in the court respawns after four seconds. Residents are safe.

## Reading the fight

The raider alternates an overhead smash and a wider sweep after completing recovery. The raised club and the loaded shoulder tell you which is coming. His aim locks for the last 12 ticks of windup. Dodge past him or time a counter as the club crosses the front of his body.

| Input | Result |
| --- | --- |
| **3**, then **F** or right mouse | The first ten ticks of a guard shock the attacker for 42 ticks. Holding longer still blocks. |
| **1**, then **J** during windup | Interrupt with the staff to knock him down. |
| **6**, then **J** | Shortsword venom deals a point each second for three seconds. |
| Cinder shot | Fire deals one point every half second for three pulses. Igniting venom consumes it for two extra points on impact. |
| Two rime shots | Chill slows pursuit. A second hit freezes for 96 ticks. Fire and cold quench each other. |
| **7**, then **J** | A greatsword strike knocks him down and shatters ice for two extra points. A lethal cut can separate the head. |

Gather at the stock with **E**. Press **K** twice with emberroot and rimecap to inscribe both bolts. **Tab** cycles words. Fire the current word with the wand (**5**, then **J**) or use **L** for a cast that spends focus and a reagent. Timing is at 60 simulation ticks per second.

## Replay checks

The two scripts run at 1280×720 from the training court and enter the same combat cell as the village route. For a simulation trace without a graphics device, use the commands below with a clean Bones v0.11.0 checkout selected through `BONES_ENGINE`.

```sh
COURIER_TRACE=1 BONES_HEADLESS=1 BONES_DRAW=0 sh tools/court.sh raider
COURIER_TRACE=1 BONES_HEADLESS=1 BONES_DRAW=0 sh tools/court.sh counter
```

| Replay | Observed trace |
| --- | --- |
| [Raider](../tests/raider.txt) | Chill at 76, freeze at 104, shatter and fall at 188 (7 → 3 HP), counterattack at 326, lethal cut at 363. |
| [Counter](../tests/raider_guard.txt) | Shock at 177, venom at 218, ignition at 260 (7 → 4 HP), attacker active again at 324. |

The simulation owns damage and expiry. A sprite, camera impulse or arm hold cannot apply a second hit. The severed head uses the raider's middle-detail mesh split at the neck during setup. Flight and bounce use the two arenas' flat floor height. There is no wall collision on the detached part. The fall and recovery use the rig's death clip, with a timed blend back onto the feet. The melee hit gate still uses a facing cone, reach and cover. A sweep of the blade between consecutive poses would improve glancing contacts.

## Visual review for the next pass

This review compares the supplied Orravel frame to the later grass and roof-reveal captures, using the uploaded visual foundation audit, [game quality audit](GAME_QUALITY_AUDIT.md) and [game glossary](https://github.com/lucifertrj/xqcstack/blob/main/skills/game-glossary/SKILL.md). The newer captures clear the objective banner and give the paths more relief. The following are proposed comparisons at the default 120% camera.

| Priority | Observation | Next comparison |
| --- | --- | --- |
| 1. Hero silhouette | The bright staff tip and brazier merge when Ash turns toward the camera. The boots disappear in the roof shadow. | Offset the staff's resting angle and test a narrow cool rim on the hood and boots. Compare eight facings beside the brazier with the lantern full and empty. Keep the scarf the strongest red. |
| 2. Light and depth | The door glows, yet the grass beside it is almost as dark as the far wall. The broad roof planes occupy much of the foreground. | Move one existing warm light down and out to spill over the sill. Soften distant wall contrast with cool fog. Check the same path at dusk before increasing exposure or adding shadow-casting lights. |
| 3. Ground materials | The new stones have varied outlines, but dark seams and repeated striations compete with the player's feet. | Reduce the ground's inner ink and normal strength. Let grit, moss and dirt bridge selected joints. Keep thick bevel highlights on a few worn lips. Compare under a single grazing light. |
| 4. Occlusion | Roof cutaways can leave a bright chimney or a hard wall cap beside Ash. | Fade chimney and roof as one group. Hold the reveal while crossing a doorway and ease it back once both feet clear the threshold. Check for popping while turning in place. |
| 5. Combat | The simulation confirms contact order. Actual attack readability still needs rendered playback. | Compare the two scripts with gore on and off. Inspect feet during the coil, club alignment on contact, ice silhouette, neck seam and the first recovery step. Check reduced motion and use F4 for frame times on Metal and WebGPU. |

Keep the status effects local. Each recipe has two short layers, and fire or ice adds at most one unshadowed light in place of the windup light. Compare the combined cost with the existing lantern and two visible fires before adding more particles or full-screen effects.
