# Hub, collar and click positions (Task 2)

| Frame | Step | What happened |
| --- | --- | --- |
| 00_sketch_half_sections | Sketch | Hub and collar drawn as half-sections on paper (XZ plane): bearing pocket, lip, boss, neck, 45° cone, flange |
| 01_revolved | Revolve | Hub section turned into a solid |
| 02_click_magnets_underside | Clicks | 8 magnet pockets (Ø6.2 × 3.2) at 45° on r = 18 |
| 03_screws_underside | Screws | 4 counterbored M3 holes between the magnets, to the floor disc |
| 04_collar | Collar | The fixed column: grub-screw insert, flange magnet facing the hub |
| 05_click_test_assembled | Test | The 15-minute coupon: print this first and feel the clicks |

Fixes forced by the checks:
- Floor-1 collar 30 → 34 mm: the 45° cone cut into the neck (my own guard, an assert, caught it twice).
- Flange magnet pocket opened into solid plastic, so the magnet could not go in. It now opens from the top.
- The short collar's grub hole ended inside the cone, out of reach. It now exits the outer surface.
- Hub printed upside down: 2,246 mm³ of support. Flipped to print top-face-down: 0 mm³.
- The centring recess on the hub's bed face needed 1,029 mm³ of support. Moved to a pocket in the floor disc.

Stress check (20 N straight down, hub held at the bearing lip, PETG E 2000 / yield 40 MPa):
peak 0.21 MPa at the lip edge, safety factor 191, sag 0.002 mm. Linear static, first pass only.
