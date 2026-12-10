# Piece 01 — Artificial Intelligence: how it was made

Frames in order. The wrong turns are kept on purpose: they're part of the story.

| Frame | Step | What happened |
| --- | --- | --- |
| 01_base | Base | The shared Ø32 mm base every piece stands on, with a magnet pocket underneath |
| 02a_sketch_v1_too_fat | Sketch v1 | First sparkle: read as a fat diamond |
| 02b_sketch_v2 | Sketch v2 | Slimmer arms: finally a sparkle, but the tips were thinner than a printer can make |
| 02c_sketch_v3_blunt | Sketch v3 | Compromise: tips cut off. Printable, but stubby |
| 02d_sketch_v4_rounded | Sketch v4 | Slim arms, rounded tips. Kept |
| 03a_tower_v1_rejected | Body idea 1 | Twisting sparkle tower, "an agent in motion". Rejected: it looked like fabric and lost the icon |
| 05_assembled_v2_stubby(_iso) | Body idea 2 | Flat sparkle standing up in a slot. Works, but stubby (sketch v3) |
| 03c_sparkle_v3_final | Body, final | Sketch v4 made solid, 7 mm thick, chamfered edges. Prints lying flat with no supports |
| 04_base_with_slot | Base, final | Slot for the sparkle's tab, chapter number "01" |
| 05_assembled_front / 05b_assembled_iso | Assembled | The piece I pull out of the printer in the Opening |

Fixes the printability check forced:
- Tab 3.0 → 2.5 mm: the slot floor over the magnet was only 0.5 mm thick.
- "01" 4.5 → 7 mm: strokes were thinner than two nozzle widths.
- Tips rounded: sharp tips were 0.8 mm wide and would snap in your hand.

Print: `exports/ai_piece/ai_sparkle_print_flat.stl` (lay flat, blue PLA) + `ai_base.stl` (grey PLA),
0.2 mm layers, no supports. Push a 5 × 2 mm magnet into the base, press the sparkle into the slot.
