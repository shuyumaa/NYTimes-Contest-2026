# Print sheet (filled in as parts are finished)

## Print first: click test (15 min)
`exports/hub/hub_click_test.3mf`: PETG HF, 0.2 mm layers, no supports. The hub prints top-face-down
(use `hub_print.3mf` for the real ones). Press in one 608 bearing, glue 8 × 6×3 mm magnets in the hub
(same pole up) and 1 in the collar (opposite pole up), slide both on the Ø8 rod and turn: you should
feel 8 clicks. Too stiff: keep it. Too weak: try N52 magnets or tell me to shrink the 1 mm gap.

## Floors and walls
| File | Material | Count | Notes |
| --- | --- | --- | --- |
| `exports/floor/disc_floor1.3mf` … `disc_floor4.3mf` | PLA matte stone grey | 1 each | Top face up, 0.16 mm layers, no supports. Each floor has its own disc (see "The whole tower") |
| `exports/floor/floor_disc_with_bay.step` | PETG (bay + lid) | 4 | Bay and lid split in Bambu Studio; open side down |
| `exports/wall/wall_section.3mf` | PLA matte charcoal | 3 (+ `wall_section_floor3.3mf` ×1) | Upright, 0.16 mm layers, no supports; Ø4 × 12 wooden dowels between sections |

## Cellar
| File | Material | Count | Notes |
| --- | --- | --- | --- |
| `exports/cellar/cellar_print.3mf` | PLA matte charcoal | 1 | Upright, 0.2 mm layers, **no supports** (the battery cavity roof is a 30 mm bridge: fine on the P2S). ~8 h |
| `exports/cellar/portcullis_print.3mf` | PLA matte charcoal (dry-brush iron later) | 1 | Flat on its back, 0.12 mm layers |
| AAA lid (in `cellar_with_lid_and_portcullis.step`) | PETG | 1 | Flat |

Assembly: press the Ø8 rod 35 mm into the newel (a drop of CA), tighten the M3 grub from the back.
The newel is floor 1's collar: glue one 6×3 magnet in its top pocket, pole as the collars'.
Do **not** print `collar_floor1`. Stick 1 mm felt as a ring (r 20–64) under the base.
Start sockets take 5×2 magnets (the 6×3 is too tall for the cellar floor).

## Stairs
| File | Material | Count | Notes |
| --- | --- | --- | --- |
| `exports/stair/stair.3mf` | PLA matte ash grey | 4 | Upright, 0.2 mm layers, 15 % infill, no supports |
| `exports/stair/cellar_stair.3mf` | PLA matte charcoal | 1 | Upright, no supports |

Each flight is located by two 1.75 mm filament offcuts (≈ 5 mm long) in its pin holes, then glued.

## Rooms: floor 1 (Hall of Echoes) and floor 2 (Scriptorium)

Files in `exports/rooms/`. Nozzle 0.2, layers 0.08, PLA unless noted. Props glue down after painting; wall props glue to the wall.

| File | Material | Notes |
| --- | --- | --- |
| hall_01_pool_basin.3mf | Grey PLA | Upright; the wire channel lines up over the 90° up-hole |
| hall_02_pool_with_inlay.3mf | Inlay in clear/translucent PETG | Print the inlay alone, ripples up; 2 mm thick so the LED glows through |
| hall_03_pillars.3mf | Grey PLA | Upright; tree supports for the rune grooves only |
| hall_04_rune_arch.3mf, hall_05_broken_column.3mf | Grey PLA | Wall face down on the plate is not needed: they print upright |
| hall_06_rubble.3mf | Grey PLA | Drum on its flat |
| scriptorium_01_candelabrum.3mf, scriptorium_02_lectern.3mf | Brown PLA | Upright; clear the wire channels with a 1.5 mm drill |
| scriptorium_03_chest_and_books.3mf | Brown / cream PLA | |
| scriptorium_04_shelves.3mf | Brown PLA | Back down; bridges over the books, no supports |
| scriptorium_05_railing.3mf | Brown PLA | Upright |

`floor1.step` and `floor2.step` hold each floor assembled, for checking fit in another program.

## Rooms: floor 3 (Camera Obscura), floor 4 (Battlements), the dungeon, the roof

Files in `exports/rooms/` (roof in `exports/roof/`). Nozzle 0.2, layers 0.08, PLA unless noted.

| File | Material | Notes |
| --- | --- | --- |
| obscura_01_lens_port.3mf | Grey PLA; lens in clear PETG | Glue to the wall at 135°, z 52; feed the LED wire through the tap |
| obscura_02_screen.3mf | Brown frame; cream linen | Tree supports under the frame head (accepted) |
| obscura_print_portraits.3mf | Brown PLA | Face-up, no supports; hang on 2 mm foam pads |
| obscura_04_map_table.3mf | Brown PLA | Tree supports under the top; lantern wire down the pedestal into the 90° up-hole |
| battlements_print_plinth.3mf | Grey PLA | Upside down; foot chamfer keeps support small. Glue a 6×3 magnet in the socket pocket (same pole as the start sockets) |
| battlements_print_crane.3mf, battlements_print_scaffolds.3mf | Brown PLA | Lying flat; scaffolds glue to the wall |
| battlements_04_stone.3mf | Grey PLA | |
| dungeon_01_torch_strap.3mf | Charcoal PLA; flames in translucent orange | Wire runs inside the strap to the tap at z 33 |
| dungeon_02_chains.3mf | Charcoal PLA | Tree supports under the links |
| dungeon_03_throne.3mf | Charcoal PLA | On its base; stands outside the cellar, not glued |
| ../roof/roof_print.3mf | Charcoal PLA, 0.16 layers on a 0.4 nozzle | Lifts off; sits on three Ø4 × 9.5 wooden dowels (4.5 in the wall, 5 proud) in wall 4 |
| ../wall/wall_section_floor3.3mf | Charcoal PLA | Use this for floor 3's wall (it has the lens tap); the other three are the plain section |

`exports/cellar/cellar_print.3mf` was re-exported: it now has the torch tap at z 33.
`floor3.step`, `floor4.step` and `cellar_dressed.step` hold each floor assembled.

## The whole tower (Task 8)

- **Discs:** print each floor's own disc, not one disc four times: `exports/floor/disc_floor1.3mf` … `disc_floor4.3mf`. Their stair holes, stair pin holes and collar bores differ. PLA matte stone grey, top face up, 0.16 mm layers, no supports.
- **Spindle:** cut the 500 mm Ø8 rod to **318.5 mm**. Press it 35.5 mm into the newel and grub it. Its top stops 0.5 mm under floor 4, below the plinth's peg.
- **Collars (floors 2–4):** print in **grey PETG**. They are the tower's central column on camera.
- **Assembly:** cellar → spindle → floor 1 (hub + 608, on the newel) → collar 2 → floor 2 → collar 3 → floor 3 → collar 4 → floor 4. Then stack the wall sections on Ø4 dowels, and lift the roof crown on last.
- **Film pose:** floor 1 at click 2, floors 2 and 3 at click 1, floor 4 at click 2. Count clicks counter-clockwise from the stair facing +X, seen from above.
