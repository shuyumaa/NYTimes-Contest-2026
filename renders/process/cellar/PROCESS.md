# The Dungeon cellar (Task 4)

| Frame | Step | What happened |
| --- | --- | --- |
| 00_plan_sketch | Sketch | Plan first: drum, newel, 4 start spaces at the back, the tomb, the lintel, the floor slabs chalked in. The thin circle (r 64) is where floor 1's battery bay swings: nothing tall may stand inside it |
| 01_drum | Drum | Ø240 slab and 270° of wall, 50 mm tall, open to the camera |
| 02_newel_spindle_socket | Newel | Stone column on the axis: Ø8 press-fit spindle socket 35.5 mm deep, M3 grub insert on the far side, floor 1's click magnet in its top |
| 03_start_spaces | Start | The heroes' 4 sockets, set by hand along the back wall where the lens sees them |
| 04_tomb_bay_underside | Bay | The 2×AAA holder hides in a stone tomb, opened from below (lid, 2 M3, switch slot) |
| 05_portcullis_from_camera | Gate | Straight stone lintel with the iron grille half raised, dropped into two slots |
| 06_final_from_camera / 07_final_iso | Final | Lit previews |
| 08_portcullis_print_bed | Print | The portcullis lies on its back: no supports |

Critique pass (3 things that looked computer-made):
1. The newel read as a machined spool. Fixed: two stone bed joints, so it is a stack of drums.
2. The tomb was a plain box. Fixed: a sunk lid panel with a crack drawn across it by hand.
3. The lintel's edges were razor sharp. Fixed: a worn 1.5 mm lower front edge.
Kept on purpose: the portcullis bars are evenly spaced. Forged iron is the one regular thing down here.

Fixes forced by the checks:
- Cross joints in the floor stopped 0.2 mm short of the long joints: slivers and an invalid solid. Each now ends exactly on the long joint's centreline.
- A head joint ending exactly at the tip of a V bed joint made a zero-length edge. Head joints now stop 0.25 mm inside the V.
- A felt recess under the base would have been a 44 mm bridge on the bed. Dropped: the felt ring sticks on flat.
- The portcullis was first exported upside down (bars in mid-air, 2.8 cm³ of support). Flipped: 0.
- Printing check: cellar OK (the support estimate is the 30 mm bridge over the hidden battery cavity, which the P2S bridges); portcullis OK, no warnings.
