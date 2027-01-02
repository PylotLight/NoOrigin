# Orravel residents — schedules, navigation and conversations

The goal is a small systemic village, rather than a stage of idle decorative actors. The first vertical slice uses two existing rigged characters, **Maren Holt** and **Pell**, with local routines and conversation trees. This is Blood logic and the pinned Bones toolkit; no LLM at runtime.

## What runs

- A deterministic 60-second **accelerated village day**, in a separate surface simulation clock. The clock runs only whilst the Orravel gameplay scene is active. The simulated title, a pause menu, conversation, and time underground do not advance it. Each phase is a goal with a world coordinate and a role activity.
- **Maren:** tends the hearth, walks to work outside the workshop, returns to rest by her home. **Pell:** checks the ward, patrols the lantern trail, returns to rest.
- Each actual resident uses a native Bones physics character capsule and Level.way (full path from the level's generated navigation mesh) with bounded movement. The capsule steps up/down walkable heights, gravity keeps feet grounded, static/dynamic collision constrains progress, and stuck routes are retried after a wait. No direct pose teleport across geometry or trial through a missing path. NPCs wait rather than cheat through a wall.
- The existing character animation pipeline presents measured forward movement. The label distinguishes destination activity from travel or waiting. The old costume gallery remains independent, including the Cantor.
- **T** near a visible resident opens their conversation; **R3** is the gamepad binding. Buttons (mouse/touch), number keys 1–4, and **Esc** (leave) work whilst the live world is set aside. T is separate from gathering and the Nereth gate interaction on E. Combat is not advanced through the dialogue.
- Dialogue branches are deterministic data in the DialoguePage/DialogueChoice vocabulary. Maren explains magic and Nereth; after a real spell is inscribed, another choice appears. Pell discusses wards and the route. Asking questions records run-local facts, so a greeting can acknowledge heard advice. There are no invented quest rewards, automatic spells, campaign completions or fabricated memories.

## Structure

| Layer | Current carrier | Next extension |
|---|---|---|
| NPC identity and canon | existing content character definitions; role adapter | stable character id instead of model-file mapping as additional residents arrive |
| Time and routine | resident_stop(role, local_ticks) | simulation hour/day, schedule data authored outside the runtime, shift/weather/festival variants |
| Goal / activity | RoutineStop, ResidentState | priorities, activity duration, reachable dynamic stations, reserve/claim shared resource, interruption queue |
| Movement | Level.way, capsule step, stall timer | crowd planner or local avoidance, door traversal, sensible reroutes and pursuit; head/hand IK on steep slopes |
| Social | ResidentFacts, Dialogue, DialoguePage, DialogueChoice | per-character disposition, relationship/rumour/fact table, branching/speech skill checks, memory of important actions |
| Progress | inspect genuine sim.Pack | explicit quest acceptance, objectives with evidence, rewards via atomic sim transactions |
| Persistence | state structs held in current game, reset new session | versioned save of stable NPC ids, routine progress, current zone, durable facts and quest ledger; validate old saves |
| Presentation | real skinned actors + existing gait, native dialogue panel | hand activity animations, use props, workbench actions, sleep/sit, gaze, conversation camera, optional voice |

The current residents navigate to outdoor stations only. Reaching work/tend/rest/inspect is an activity state, not yet a fully authored blacksmith or hearth animation. No interior doors, crowd-scale GOAP, survival needs, day/night lighting clock, dynamic marriages/jobs or offscreen world simulation yet. The scalable next milestone is to extract role schedule data to content tables, add reservable activity affordances, prioritize urgent needs over ordinary tasks and add a real quest ledger. Define behavior by goals and conditions, with deterministic transitions rather than an opaque freeform agent.

## Validation

    sh tools/court.sh check
    NOORIGIN_VILLAGE=1 KIT_MENU=play COURIER_NPCS_TRACE=1 BONES_HEADLESS=1 BONES_DRAW=0 BONES_FRAMES=3000 sh tools/court.sh play
    NOORIGIN_VILLAGE=1 KIT_MENU=play BONES_HEADLESS=1 BONES_DRAW=0 BONES_FRAMES=180 BONES_SCRIPT="$PWD/tests/resident_dialogue.txt" sh tools/court.sh play

The first replay exposes actual native positions/activities at 180-tick intervals. The second tries a real approach to Maren, T, a branch, back and Esc.

### Observed native evidence (elevated Vessan scene)

- Pinned source check and all 108 pre-terrain recipes; 76 pure + 70 native tests passed (146 total).
- Native no-draw 4200-frame replay using the final elevated surface asset directory: all 77 things loaded. Maren moved from hearth to workshop, rest, and back to hearth through a full clock wrap. Pell walked the lookout route, climbed to y=2.2805 m, and came back downhill toward rest. No simulated route teleport or rendering substitute.
- Native 180-frame input replay on that same elevated level: walking toward Maren, T opened her dialogue, 1 selected magic advice (node 1), 1 returned to topics (node 0), Esc closed it. Pure graph tests additionally verify Pell's branches, invalid choice rejection, remembered advice, pack-derived topic visibility, and no false campaign completion.
- Native graphical dialogue polish on Mac, normal-speed day/night art, prop animations, and longer-run multi-NPC congestion remain future validation.

## Becoming a systemic settlement (post-vertical slice)

1. **Semantic places and time.** Give every door, bed, bench, oven, hearth and general assembly a stable affordance ID, nav socket, owner/permission, item/tool requirements and occupancy. Add an authored village calendar rather than inferring time from appearance; run-time schedules are data per character and weekday, not per-character code branches. Load only the currently simulated blocks.
2. **Goal selection and action chain.** Routine schedules provide ordinary goals, not imperatives. Each NPC retains schedule, active goal, committed action, interruption stack, needs, wounds, supplies, learned facts and disposition. At an affordable cadence (e.g. staggered 2–5 Hz) select among goals by stable priority/urgency/applicability, with a hysteresis cost for switching. Resolve goals to a compact chain: find station → reserve → navigate → face → use tool → satisfy need/produce item → release. Check requirements again before each atomic action. If weather, obstacle, injury, intrusion, dialogue or station contention interrupts it, either suspend/replan or cancel and release the claim. Per-tick capsule/animation continues independently of high-level decision cadence.
3. **Activity and daily life.** The first useful actions are: rest on a bed/bench, eat from actual pantry stock, cook/forge from a well-defined recipe, visit a friend, maintain one ward, gather a resource from a known point, take shelter, patrol, and flee dangerous events. Sim operations own every item transfer. Add tool/prop placement and actual body animation per affordance. Visual gestures must not award resources or mutate world state.
4. **Social and quests.** Introduce a typed dialogue graph with stable node and choice IDs, predicates over witnessed facts/quest state/items/relationships/location/current activity, optional explicit skill checks, and atomic effects. Conditions can hide or disable choices with clear text. An accepted quest gets a separate ledger entry; completion consumes evidence once and delivers reward once. Favour authored topics over generated text for canon; optional incidental voice later is just presentation.
5. **Persistence and distance.** Save stable NPC, destination and station IDs, calendar, inventory, facts, relationship values and quest ledger. Restore claims only if station still exists. A low-frequency offscreen simulation advances coarse schedules and explicit transactions without simulating skinned bodies; on return instantiate each resident at a validated station/nav point, never inside a door or on an unreachable cliff. Scene transitions must not reset narrative facts except on a new run.
6. **Regression and performance.** Test deterministic day repeatability, blocked stations, reservation conflicts, reopening dialogue, invalid choices, altered availability, consistent save restoration, no duplicate reward and scene-transition isolation. Record nav retries, AI goals per second, active agents and frame budgets. Increase resident count in small steps and retain a deterministic two-character test map as the baseline.
