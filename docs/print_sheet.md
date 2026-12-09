# Print sheet (filled in as parts are finished)

## Print first: click test (15 min)
`exports/hub/hub_click_test.3mf`: PETG HF, 0.2 mm layers, no supports. The hub prints top-face-down
(use `hub_print.3mf` for the real ones). Press in one 608 bearing, glue 8 × 6×3 mm magnets in the hub
(same pole up) and 1 in the collar (opposite pole up), slide both on the Ø8 rod and turn: you should
feel 8 clicks. Too stiff: keep it. Too weak: try N52 magnets or tell me to shrink the 1 mm gap.

## Floors and walls
| File | Material | Count | Notes |
| --- | --- | --- | --- |
| `exports/floor/floor_disc.3mf` | PLA matte stone grey | 4 (+1 cellar lid later) | Top face up, 0.16 mm layers, no supports. Stair hole rotates per floor: see Task 5 |
| `exports/floor/floor_disc_with_bay.step` | PETG (bay + lid) | 4 | Bay and lid split in Bambu Studio; open side down |
| `exports/wall/wall_section.3mf` | PLA matte charcoal | 4 | Upright, 0.16 mm layers, no supports; Ø4 × 12 wooden dowels between sections |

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
