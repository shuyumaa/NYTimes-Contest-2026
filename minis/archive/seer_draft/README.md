# The Faceless Seer: archived draft

**The design of every character, the Seer included, has been handed to Sean.** Nothing here is the
final piece, and nothing in this folder is developed further. Sean designs and models the
characters himself; the written portraits to design from are in `docs/characters.md`.

What is kept, as a record of where the draft stood when it stopped (2026-12-10):

- `process/` - the block-out, the revised block-out and the fit stage, as printkit drew them.
- `build.py`, `robe.py`, `arm.py` - the printkit project (CadQuery + Blender). It reached READY TO PRINT at
  the fit stage; the detail stage still had open issues on the base rim, the face cracks and one crown
  rune, and was not finished.
- `test_seer.py` - what the draft was held to.

The numbers that matter to whoever models the real piece come from the tower, not from this draft:
the throne seat is a Ø60.5 × 2.5 mm recess for a Ø60 base (`tower/spec.py` BOSS_BASE_D, FIT rotate),
and the board magnets are PIECE_MAG (5 × 2 mm).

To rebuild the draft anyway, copy `printkit.py`, `blenderkit.py` and `scad2stl.mjs` from `minis/` into
this folder and run `python build.py`.
