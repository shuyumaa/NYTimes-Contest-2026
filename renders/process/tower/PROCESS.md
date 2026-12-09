# The whole tower (Task 8)

| Frame | Step | What happened |
| --- | --- | --- |
| 00_plan | Plan | Top view: one spindle on the axis, four floors turning on it, the throne standing outside |
| 01_stacked_front | Stack | Everything as built, every floor at click 0 |
| 02_film_pose | Pose | The `film` pose: floor 1 at click 2, floors 2 and 3 at click 1, floor 4 at click 2. Each floor's stair (and the crane) is turned out of the lens's line |
| 03_mixed_clicks | Turn | A mixed pose (90°, 225°, 45°, 180°): the floors turn independently, with nothing touching |
| ../lens/floor1–4_lens | Lens | What the A7 IV sees from 210 mm in front of each open edge at 24 mm: about two storeys. A single room close-up needs 50–70 mm |
| ../hero/hero.png, turntable.mp4 | Render | Cycles. A warm key into the open front, a cool rim behind, and the torch flames glowing |
| ../hero/tower_exploded.glb | Explode | The `lift_apart` animation: the storeys rise in turn, turn to their clicks and settle |

How it is joined: each floor (disc, stair, props, hub, the 608's outer race) is a revolute joint on
the spindle, with 8 click positions. The walls, wall props, collars, the dungeon and the roof stand
still. Mechanism states: `f<n>_k<k>`, `all_k<k>` and `film`.

What putting it all together found (no single-floor check could):
1. Each collar's 45° step and Ø18 shaft ran 0.8 mm into the floor below's column base (31 mm³ on each of three floors). Fixed: floors 1–3 have a Ø19 bore through the column base. Floor 4 keeps the tight bore, because its plinth peg locates in it.
2. The dungeon chain's first link ran through the torch strap's eye (8.9 mm³). Fixed: the strap is notched for the link.
3. The crane's rope ran into the hoisted stone (1 mm³). Fixed: the stone is notched for the rope.

Critique pass:
1. Floor 1's stair crosses the lens at click 0, and floors 2 and 3 at clicks 6–7. Fixed: a named `film` pose, chosen from the clicks the check finds clear.
2. The collars read as black plumbing in every room. Fixed: grey PETG, so they read as the stone column the column bases imply.
3. The hero draft was flat and orange, every material the same tan. Fixed: a neutral warm key through the open front, a cool fill and rim, and glowing flames.
4. The viewer's automatic explode scatters the parts. Kept out: the explode is the GLB animation instead.

Check: `cad run tests/check_tower.py`. Exact interference at as-built plus 24 poses (8 with all floors at one click, 16 seeded random mixes); every floor 0.5 mm clear of the next; 437 mm tall; the film pose's sight lines clear.
Not checked: the poses between clicks (a turn is checked only at its clicks).
