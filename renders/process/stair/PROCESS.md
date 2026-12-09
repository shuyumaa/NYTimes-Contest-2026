# Stairs and the alignment rule (Task 5)

| Frame | Step | What happened |
| --- | --- | --- |
| 01_blockout | Block-out | The whole flight as one mass: 126° of the band r 84–104, 84 mm tall |
| 02_steps | Steps | Six equal 14 mm risers; tread widths laid out by eye (21, 19, 22, 20, 18 and a 26° landing) |
| 03_worn | Wear | Worn nosings, three treads hollowed where feet land (a little past the middle), mortar joints and courses on the outer face |
| 04_parapet | Parapet | A stepped inner parapet, none on the landing (the floor above turns there) |
| 05_aligned_two_floors | Rule | Floor 2 turned so its hole is over the landing: this is the one click in eight where you can climb |
| 06_cellar_stair, 07_cellar_with_its_stair_from_camera | Dungeon | A short 4-step flight out of the cellar to floor 1, on the right as the lens sees it |

The rule: a floor's stair (at click k) lines up with the hole above (at click h) when
(k + this floor's turns − h − upper floor's turns) is a multiple of 8. The check tries all 64
combinations: 8 line up with ≥ 2 mm clearance around the landing; in the other 56 the landing sits
under solid stone.

Critique pass:
1. The worn hollows had sharp walls and read as plaques. Fixed: their rims are softened.
2. Each step's outer face was one sheer 84 mm stone. Fixed: six courses of V joints, set off the tread heights.
3. Rises are all equal. Kept: masons cut equal rises, and an uneven stair looks wrong at once.

Fixes forced by the checks:
- My first footprint test used a polyline for the arcs, which cut 0.1 mm inside the landing and "hit" the upper disc. Rebuilt with true arcs.
- Pegs under the stair would stop it printing flat. Replaced by 1.9 mm pin holes in stair and disc (a 1.75 mm filament offcut is the pin).
- Printing check: stair OK, cellar stair OK (two joint ceilings under 1 mm; nothing to support).
