# Terrain traversal prototype

The player already has a real Bones capsule walker: fixed 60Hz `phys.Character.step` does walkable slopes, a 0.35m step, collision, dropping off ledges and gravity. We keep that and drive the animation with actual collision heights instead of a flat plane.

- **WASD / controller** walk the natural slope and low steps automatically. Collision checks use the capsule, not the picture mesh. Per-foot IK downcasts observe walkable normals and bounded reach, ignore inside-solid ray starts, and keep the crossover gait only on flat ground. The original step/walk/weapon timings remain unchanged.
- Walking off a higher edge keeps the native body's gravity/landing and uses Bones' Leap falling/landing pose. No invisible terrain elevator, jump-through wall, or unlimited fall immunity. There is no general jumping, climbing walls, ladders, or fall damage yet.
- **Q + direction** (or Q facing a ledge) deliberately climbs a stable waist-high ledge above the native walk-step limit, up to approximately 0.82m. The intended obstacle needs a vertical face in reach, a flat top, support underneath the whole landing stance and upright capsule headroom. Thin rails, high walls, moving supports, airborne attempts and blocked headroom are refused. Low stairs need no Q.
- Successful climbs use 38 fixed ticks (~0.63s), each a collision-rechecked swept path. The path lifts, crosses, then settles; it's not a teleport to the destination. A new obstruction aborts at the last safe location and returns the capsule to gravity. The pose reaches for the ledge, tucks the knees, and restands; the weapon is stowed while both hands are occupied. This is an authored game-scale POC rather than a free-climbing simulation.
- Q will not override existing attack, cast, dodge, block or knockback. Inputs cannot start a competing action during the climb. Contact/ward/fuel/world tick timing continues. Damage can interrupt, and previous movement/cloth state clears on level transition.

## Verify

```sh
sh tools/court.sh check
COURIER_TRACE=1 BONES_HEADLESS=1 BONES_DRAW=0 sh tools/court.sh replay
COURIER_TRACE=1 BONES_HEADLESS=1 BONES_DRAW=0 sh tools/court.sh climb
```

The native tests instantiate actual Bones worlds: ordinary 0.22m step and descent; real sloping heightfield; bounded 0.62m crate mantle and drop; too-high and narrow tops, ceiling, airborne refusal; obstacle introduced in mid-climb; and true per-foot ray height with inside-wall rejection. The existing movement/contact/weapon tests remain in the same entrypoint. With `COURIER_TRACE=1`, `traversal <tick> <x> <y> <z> grounded=<bool> climb=<bool> stage=<tick>` logs actual capsule motion. Visual polishing of the ledge pose/hand placement and performance remains a physical-Mac gameplay gate.

### Native village replay evidence

`tests/climb_route.txt` starts from the ordinary village spawn, uses WASD/Shift to reach the workshop practice corner, walks onto the 0.22m step, faces the 0.62m crate, presses Q, then walks south off the open edge.

Observed capsule trace in the actual native game (Linux, graphics-disabled physical world, final terrain asset checkout):

| Event | Actual position/tick |
|---|---|
| Ordinary low step | y=0.2352m (including capsule skin), grounded |
| Deliberate mantle start | tick 296, x=4.555m, z=3.1018m |
| 38 swept climb steps | ticks 296–333, landing x=5.3342m, y=0.655m |
| Native settle on crate | tick 340, grounded y=0.6352m |
| Walk south onto floor | tick 380, grounded y=0.0152m |

This is a scripted test of the actual environment from the normal spawn, not a physics bypass. It does not certify the pose quality at real Mac display rates. The additional imported Ash rig slope test checks real world heel/ball contacts during a 120-tick uphill walk.
