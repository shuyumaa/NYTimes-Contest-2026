# Print sheet: the tower

Every tower part, plate by plate, for the Bambu P2S with the AMS 2 Pro, sliced in Bambu Studio.

- **Characters:** not here. They're yours, and they have empty slots at the end.
- **Files:** in `exports/`, rebuilt from the current models with `cad run exports/export_parts.py`.
- **Check:** `python -m pytest tests/check_print_sheet.py`. It checks that every export is on
  exactly one plate, that each plate fits the 246 × 246 mm bed, and that the filament adds up.
- **Grams:** estimated from each mesh at about 45 % of solid (walls plus 15 % infill), plus 10 %.
  Bambu Studio's own figure after slicing is the real one.

**Bambu Studio, every plate:**
- Printer: P2S, textured PEI plate.
- X-Y hole and contour compensation: 0 (the fits are in the models).
- Precise wall: on.
- Load a 3MF as geometry only, and answer "No" to "single object with multiple parts".
- Nozzle: 0.4 for structure, 0.2 for room props (0.08 mm layers), as each row says.

## Print first: the click test (15 min)

Print `hub/hub_click_test.3mf` (plate 1) before anything else.
1. Press in one 608 bearing.
2. Glue 8 × 6×3 mm magnets in the hub, same pole up, and 1 in the collar, opposite pole up.
3. Slide both onto the Ø8 rod and turn it. You should feel 8 clicks.

Too stiff: keep it. Too weak: try N52 magnets, or tell me to shrink the 1 mm gap.

## Plates

| Plate | Files | Count | Filament | Nozzle, layer | Supports, brim | Grams |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Click test | `hub/hub_click_test.3mf` | 1 | PETG HF Black | 0.4, 0.2 mm | none | 24 |
| 2 Hubs | `hub/hub_print.3mf` | 4 | PETG HF Black | 0.4, 0.2 mm | none; top face down | 52 |
| 3 Collars, floors 2–4 | `hub/collar_floors_2_4.3mf` | 3 | PETG HF Black | 0.4, 0.16 mm | none | 51 |
| 4 Cellar | `cellar/cellar_print.3mf` | 1 | PLA Matte Charcoal | 0.4, 0.2 mm | none (the battery roof is a 30 mm bridge); about 8 h | 273 |
| 5 Portcullis | `cellar/portcullis_print.3mf` | 1 | PLA Matte Charcoal | 0.4, 0.12 mm | none; flat on its back | 11 |
| 6 Disc, floor 1 | `floor/disc_floor1.3mf` | 1 | PLA Matte Ash Grey | 0.4, 0.16 mm | none; top face up | 131 |
| 7 Disc, floor 2 | `floor/disc_floor2.3mf` | 1 | PLA Matte Ash Grey | 0.4, 0.16 mm | none; top face up | 131 |
| 8 Disc, floor 3 | `floor/disc_floor3.3mf` | 1 | PLA Matte Ash Grey | 0.4, 0.16 mm | none; top face up | 131 |
| 9 Disc, floor 4 | `floor/disc_floor4.3mf` | 1 | PLA Matte Ash Grey | 0.4, 0.16 mm | none; top face up | 131 |
| 10 Wall sections | `wall/wall_section.3mf` | 3 | PLA Matte Charcoal | 0.4, 0.16 mm | none; upright, one per plate | 716 |
| 11 Wall, floor 3 | `wall/wall_section_floor3.3mf` | 1 | PLA Matte Charcoal | 0.4, 0.16 mm | none; it has the lens tap | 239 |
| 12 Roof | `roof/roof_print.3mf` | 1 | PLA Matte Charcoal | 0.4, 0.16 mm | none | 53 |
| 13 Stairs | `stair/stair.3mf` | 4 | PLA Matte Ash Grey | 0.4, 0.2 mm, 15 % infill | none; upright, one per plate | 515 |
| 14 Cellar stair | `stair/cellar_stair.3mf` | 1 | PLA Matte Charcoal | 0.4, 0.2 mm | none; upright | 56 |
| 15 Throne | `rooms/dungeon_03_throne.3mf` | 1 | PLA Matte Charcoal | 0.4, 0.2 mm | none; on its base | 149 |
| 16 Dungeon iron | `rooms/dungeon_01_torch_strap.3mf`, `rooms/dungeon_02_chains.3mf` | 1 | PLA Matte Charcoal | 0.2, 0.08 mm | tree supports under the chain links | 2 |
| 17 Hall stone | `rooms/hall_01_pool_basin.3mf`, `rooms/hall_03_pillars.3mf`, `rooms/hall_04_rune_arch.3mf`, `rooms/hall_05_broken_column.3mf`, `rooms/hall_06_rubble.3mf` | 1 | PLA Matte Ash Grey | 0.2, 0.08 mm | tree supports for the pillar rune grooves only | 14 |
| 18 Pool inlay | `rooms/hall_02_pool_with_inlay.3mf` | 1 | PLA Translucent Cyan | 0.2, 0.08 mm | none; ripples up, 2 mm thick so the LED glows through | 2 |
| 19 Scriptorium wood | `rooms/scriptorium_01_candelabrum.3mf`, `rooms/scriptorium_02_lectern.3mf`, `rooms/scriptorium_03_chest_and_books.3mf`, `rooms/scriptorium_05_railing.3mf` | 1 | PLA Matte Dark Brown | 0.2, 0.08 mm | none; clear the wire channels with a 1.5 mm drill | 5 |
| 20 Shelves | `rooms/scriptorium_04_shelves.3mf` | 1 | PLA Matte Dark Brown | 0.2, 0.08 mm | none; back down, bridges over the books | 27 |
| 21 Obscura wood | `rooms/obscura_02_screen.3mf`, `rooms/obscura_04_map_table.3mf`, `rooms/obscura_print_portraits.3mf` | 1 | PLA Matte Dark Brown | 0.2, 0.08 mm | tree supports under the screen head and the map table top | 14 |
| 22 Grey props | `rooms/obscura_01_lens_port.3mf`, `rooms/battlements_04_stone.3mf`, `rooms/battlements_print_plinth.3mf` | 1 | PLA Matte Ash Grey | 0.2, 0.08 mm | the plinth prints upside down; its foot chamfer keeps the support small | 22 |
| 23 Battlements timber | `rooms/battlements_print_crane.3mf`, `rooms/battlements_print_scaffolds.3mf` | 1 | PLA Matte Dark Brown | 0.2, 0.12 mm | none; lying flat (scaffolds in two rows) | 11 |

The pool inlay used to be listed in clear PETG. It's now translucent cyan PLA, which is what the
spec's buying list has. Paint the inside with Tamiya Clear Blue thinned until it's barely there,
then dust celadon on top, so it glows pale green-grey and not cyan.

## Filament totals

| Filament | Plates | Needed | The spec buys |
| --- | --- | --- | --- |
| PLA Matte Charcoal | 4, 5, 10, 11, 12, 14, 15, 16 | 1499 g | 2 kg |
| PLA Matte Ash Grey | 6–9, 13, 17, 22 | 1075 g | 2 kg |
| PLA Matte Dark Brown | 19, 20, 21, 23 | 57 g | 1 kg |
| PLA Translucent Cyan | 18 | 2 g | 0.5–1 kg |
| PETG HF Black | 1, 2, 3 | 127 g | 1 kg |
| PLA Matte Ivory White, PLA Translucent Clear | none of the tower's parts | 0 g | kept for your characters |

## Characters: your files go here

These slots are empty on purpose: you design and model every character. The tower is built to
take them:
- Board sockets are Ø33 mm, and each has a 6 × 3 mm magnet under the floor.
- Piece bases are Ø32 mm, with a 5 × 2 mm magnet in the underside.
- Pieces that start in the cellar must stay under 46 mm tall.

`docs/characters.md` has the written portrait of each one.

| Character | Base | Your file | Filament and settings |
| --- | --- | --- | --- |
| Faceless Seer | Ø60 mm into the throne's Ø60.5 × 2.5 mm seat; 5 × 2 magnet | | |
| Apprentice | Ø32 mm; 46 mm tall at most | | |
| Blank Piece | Ø32 mm; 46 mm tall at most | | |
| Echo Wisp (× 4) | Ø32 mm | | |
| Archivist | Ø32 mm | | |
| Echo Smith | Ø32 mm | | |
| Obscura Keeper | Ø32 mm; CR2032 bay if the lantern is lit | | |

`exports/ai_piece/` holds an earlier draft of the opening's first piece, "Artificial Intelligence".
It's a character, so it's yours to keep, change or replace. It isn't on the plates above.

## Assembly notes

**Cellar**
- Press the Ø8 rod 35 mm into the newel with a drop of CA, then tighten the M3 grub from the back.
- The newel is floor 1's collar. Glue one 6×3 magnet in its top pocket, same pole as the collars'.
  Don't print `collar_floor1`.
- Stick 1 mm felt as a ring (r 20–64) under the base.
- The start sockets take 5×2 magnets (a 6×3 is too tall for the cellar floor).

**Stairs**
- Each flight is located by two 1.75 mm filament offcuts (about 5 mm long) in its pin holes, then
  glued.

**Rooms**
- Glue the props down after painting. The wall props glue to the wall.
- The lens port glues to the wall at 135°, z 52. Feed the LED wire through the tap.
- The map table's lantern wire runs down the pedestal into the 90° up-hole.
- Hang the portraits on 2 mm foam pads.
- The scaffolds glue to the wall.
- The torch wire runs inside the strap to the tap at z 33.
- The throne stands outside the cellar and isn't glued.
- The plinth takes a 6×3 magnet in its socket pocket, same pole as the start sockets.

**The whole tower**
- **Discs:** print each floor's own disc. Their stair holes, stair pin holes and collar bores differ.
- **Spindle:** cut the 500 mm Ø8 rod to 318.5 mm. Press it 35.5 mm into the newel and grub it. Its
  top stops 0.5 mm under floor 4, below the plinth's peg.
- **Collars (floors 2–4):** they're the central column on camera. Prime the PETG with a plastic
  primer, then paint each one in its room's stone.
- **Order:**
  1. cellar
  2. spindle
  3. floor 1 (hub and 608, on the newel)
  4. collar 2, then floor 2
  5. collar 3, then floor 3
  6. collar 4, then floor 4
  7. the wall sections, stacked on Ø4 dowels
  8. the roof crown last, which sits on three Ø4 × 9.5 wooden dowels in wall 4
- **Film pose:** floor 1 at click 2, floors 2 and 3 at click 1, floor 4 at click 2. Count clicks
  counter-clockwise from the stair facing +X, seen from above.

**STEP files:** `floor1.step` … `floor4.step` and `cellar_dressed.step` hold each floor assembled,
for checking fit in another program.
