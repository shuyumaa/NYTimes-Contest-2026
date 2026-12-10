# Lighting and wiring (Task 9)

Eleven LEDs on five circuits. **No wire ever crosses a turning joint.** LEDs on a floor's disc ride with
that floor and run from its own CR2032 under the disc. LEDs glued to the fixed wall run down a hidden
conduit to the 2×AAA pack in the Dungeon's tomb.

All LEDs are the pre-wired 3 V kind with the resistor already on the lead (0603 "micro LEDs" or
flicker "candle" LEDs). Each draws about 5 mA. Checked by `cad run tests/check_wiring.py`.

## Per circuit

| Circuit | LED | Where | Colour | Light | Battery | Draw | Runtime (est.) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Floor 1** Hall of Echoes | 1 | Under the scrying pool's cyan inlay | Cyan / ice blue | Steady | CR2032 in the floor's bay | 5 mA | ~40 h |
| **Floor 2** Scriptorium | 5 | Candelabrum (3 cups) and lectern (2 cups) | Warm white flicker | Flicker | CR2032 | 25 mA | ~5–6 h (a CR2032 sags at this draw: put a fresh cell in for each shoot day) |
| **Floor 3** Camera Obscura | 1 | Map-table lantern | Warm white | Steady | CR2032 | 5 mA | ~40 h |
| **Floor 4** Battlements | 1 | Crane lantern | Warm white | Steady | CR2032 | 5 mA | ~40 h |
| **Cellar** (wall LEDs) | 3 | Torch sconces ×2 (dungeon strap), lens port (floor 3 wall) | Flicker ×2 (amber-orange); amber, steady (lens) | Flicker, steady | 2×AAA in the tomb | 15 mA | ~60 h alkaline |

Runtimes are rough: a CR2032 gives about 200 mAh at low draw and less at 25 mA, and AAA alkalines
about 1000 mAh. Each holder has its own switch, so switch off between takes.

2×AAA gives 3.0 V fresh and about 2.4 V near flat. The 3 V LEDs dim as it falls, which is fine on
camera: change the pair when the torches look tired.

## Wiring diagram

```
 FLOOR n (turns)                                   FIXED WALL + CELLAR
 ───────────────                                   ───────────────────
  LED pocket in a prop                              LED in a wall prop (lens port, torch cup)
     │  Ø1.6 hole down through the prop                │  Ø1.6 tap through the wall's inner face
     ▼                                                 ▼
  up-hole Ø3 in the disc (60°, 90° or 120°)          conduit Ø3.2 at 135°, through every wall section
     │                                                 │  (sections stack on dowels; the holes line up)
     ▼                                                 ▼
  ring groove 2×2 on the disc underside (r 95)       cellar wall conduit → tap at z 33 (torches join here)
     │                                                 │
     ▼                                                 ▼
  run 2×2 to the bay (r 45, at 90°)                  run 2.4×2 under the slab
     │                                                 │
     ▼                                                 ▼
  switched CR2032 holder in the PETG bay             switched 2×AAA box in the tomb (opens from below)
```

Every LED is wired in parallel straight to its holder: red to red (+), black to black (−).

## Solder steps

1. **Test first.** Touch each LED's leads to a CR2032 before fitting it (red to +). Throw out any dead ones now.
2. **Thread before gluing.** Push the LED's leads down its prop's Ø1.6 hole before the prop is glued, and leave 30 mm hanging out of the foot.
3. **Glue the prop down** over its up-hole: the leads drop straight through the disc.
4. **Lay the leads** in the underside groove, round to the bay run. Hold them with a thin bead of PVA or a strip of Kapton tape every 20 mm.
5. **Join at the holder.** Twist all the reds together with the holder's red lead. Tin them (the iron burns off the enamel on magnet-wire leads: hold it 2–3 s), solder, then cover with 1.5 mm heat-shrink. Do the same for the blacks.
6. **Wall LEDs:** before stacking the wall sections, run a 0.3 mm fishing line through the conduit as a pull-cord. Tape the LED's leads to it and pull them down through each section into the cellar.
7. **Fit a micro 2-pin connector** (JST 1.25 mm) on each wall LED, just inside the cellar tap, so a wall section can lift off without cutting wires. Leave a 60 mm loop under the slab.
8. **Last test:** switch each holder on and look from the lens position. Re-seat any LED that shows a hot spot.

## Hide wires

- Every route is inside the print: no wire shows from the lens side.
- Paint any lead that shows inside a cup or lantern with the cup's colour (black or iron) before fitting the flame or lens.
- The underside groove faces the floor below's ceiling, so it shows only in a top-down shot of a lifted disc.
- Leave the torch flames and lens loose (a dab of Blu Tack), so the LEDs can be reached.
- Don't run any wire across the 0.5 mm gap between floors: that gap is where the floors turn.

## Shopping (added to the plan's list; the rest is already on it)

| Item | Qty | For |
| --- | --- | --- |
| Pre-wired 3 V 0603 LED, amber | 2 | The lens port (1 + a spare) |
| JST 1.25 mm 2-pin micro connector pairs | 5 | Wall LEDs, so the wall sections can lift off |
| 0.3 mm fishing line | 1 m | Pull-cord for the conduit |
| Kapton tape, 5 mm | 1 roll | Holding leads in the grooves |
| 1.5 mm heat-shrink | 1 pack | Joints at the holders |
