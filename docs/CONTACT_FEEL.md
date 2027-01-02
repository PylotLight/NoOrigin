# Contact feedback and motion presentation (Q2)

The gameplay checks remain in `motion.Strike`, `motion.Cast`, collision, room/watch state and `Goblin.step`. There is a single downstream contact stream in `game/no_origin/impact.blood`; the game produces it at accepted melee, projectile, shield, hurt, dummy, roll and foot-contact events. Sound, camera and visual feedback consume it; none can change HP or trigger another collision. Projectile contact is hooked by the Q3 spell resolver.

- `ContactEvent` carries kind, world position/direction, surface, weapon/spell, tick, power, target, optional foot index and killed status. Target 1 is Ash, 2 the raider, 0 an environmental impact. The stream persists across fixed ticks within a rendered frame.
- `Kit.hit` custom rows supply modest directional camera jolt and controller feedback. Native Kit Settings → Hits adds Camera shake and Flashes sliders; reduced-motion disables shake and local holds and scales the actor flash. Existing authored burst/sound owners remain separate from the Hit descriptor, which is deliberately `of="air"` and has no sound/effect rows.
- Normal, heavy, arrow, spell, block and hurt contacts use 2–5 local held pose ticks (two-tick blend out; capped six). Only the arms/held-prop orientation are paused; actual feet/root, movement, chest-bound live cloth, collision, hit/cast ages, fuel and buffered inputs continue. This avoids a global stall or detached cape. A roll/new weapon cancels the hold. The downstream blade trail and cloth capsules use the presented hand poses; damage endpoints use the uninterrupted authority pose.
- Acceleration from actual capsule displacement gives a bounded, damped torso lean on start/brake, separate from weapon/cast/dodge poses. Goblin hit direction adds bounded spine recoil to its existing stagger and knockback; the club IK follows afterward. Static walls occlude melee; no duplicate damage from the event stream.
- Foot contacts are rising edges of the existing foot lock with actual speed/grounded checks. Each foot has its own eight-tick anti-chatter window; no idle steps and no roll footsteps. Collision material comes from `Character.ground_kind`, with narrowly scoped known-floor semantic correction: pinned Bones assigns all static model colliders WOOD and terrain GRASS even when authored stone. The court terrace's known radius/height and named crypt stone floors correct those labels; unknown rooms, elevated props, actual ice/water and moss floor pass through. Decorative/nonphysical puddles still need authored state to emit water sounds.
- Live mantle collision velocities are capped at 12 m/s and a non-finite/out-of-bounds mesh is discarded and rebuilt at the next fixed tick. This is defensive near-character reliability, not room/weapon cloth collision.

## Reproduce

```sh
sh tools/court.sh check
COURIER_TRACE=1 BONES_HEADLESS=1 BONES_DRAW=0 sh tools/court.sh replay
COURIER_TRACE=1 BONES_HEADLESS=1 BONES_DRAW=0 sh tools/court.sh gear
COURIER_TRACE=1 BONES_HEADLESS=1 BONES_DRAW=0 sh tools/court.sh cloth
```

Trace prints a `contact <tick> <kind> surface=<surface> target=<id> foot=<index>` line per accepted event. Native tests check isolated landing edges, local hold masks and strike timing, camera profile mapping, real static-wall occlusion, body lean and cloth attachment/stretch bounds. Final input/weapon/cloth visual and latency tuning still needs the actual Mac and WebGPU browser with the integrated sound/visual branch. A local arm hold is intentionally subtler than freezing the whole scene; tune visually before extending it to torso or changing authoritative timing.
