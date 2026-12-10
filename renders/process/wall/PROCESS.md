# Outer stone wall (Task 3)

| Frame | Step | What happened |
| --- | --- | --- |
| 00_masons_elevation | Sketch | The wall unrolled flat, like a mason's drawing: six courses of different heights, stones set by hand |
| 01_shell | Shell | 270° ring, Ø240 × 8 mm, 90.5 mm tall; the 90° gap faces the camera |
| 02_courses | Courses | Raked bed joints (45° V, so they print without support) |
| 03_stones | Stones | Head joints from the hand-laid table, broken bond, no two stacked joints |
| 04_final_inside_from_camera | Final | What the lens sees through the open front |
| 05_final_back | Final | The back, with dowel holes and the wire conduit |

Critique pass:
1. Every stone was a perfect flat face. Fixed: 10 stones sunk 0.4 mm, set by hand from a list.
2. Every corner was crisp. Fixed: 7 chipped corners, placed one by one.
3. Courses repeat inside and out. Fixed: the inner face uses the courses in a different order.

Fixes forced by the checks:
- Square bed joints: 29 overhang warnings. Changed to V joints at 45°.
- The CAD printing check ran out of its face budget (NOT CHECKED), so I checked the exported STL instead.
- Sunk stones left 0.09 mm slivers beside them. They now span the joint centrelines exactly.
- Printing check on the STL: OK, thinnest wall 1.85 mm.
