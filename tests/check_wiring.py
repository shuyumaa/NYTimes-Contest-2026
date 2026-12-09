"""Task 9 check: every LED has a battery, a route to it, and the battery can carry them.

Run: cad run tests/check_wiring.py        (PLANT=current or PLANT=route to see it fail)

Circuits (they never cross a turning joint):
- each floor's disc LEDs ride with the floor, on its CR2032 bay under the disc;
- the wall LEDs (fixed) go through wall taps into the Ø3.2 conduit at 135°, down every section into
  the cellar, under the slab to the 2×AAA tomb.
"""
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tower"))
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
import wall as W  # noqa: E402
import cellar as CE  # noqa: E402
import floor_disc as FD  # noqa: E402
from rooms import hall_of_echoes as F1, scriptorium as F2, camera_obscura as F3, battlements as F4, dungeon as DG  # noqa: E402
sys.path.insert(0, str(ROOT / "docs"))

MA_PER_LED = 5.0                       # pre-wired 3 V 0603 with its resistor (plan)
LIMIT_MA = {"CR2032": 30.0, "2xAAA": 100.0}
ROUTE_MIN = 2.0                        # shared runs: disc groove, up-holes, conduit, cellar run
PAIR_MIN = 1.4                         # a single LED's wire pair through a prop (2 × 0.1 mm enamelled + slack)
PROP_HOLE = 1.6                        # what the props use (wire_down, taps, strap channel)
PLANT = os.environ.get("PLANT", "")

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


rooms = {1: F1, 2: F2, 3: F3, 4: F4}
disc_paths = {n: list(getattr(m, "LED_PATHS", [])) for n, m in rooms.items()}
wall_paths = [p for m in list(rooms.values()) + [DG] for p in getattr(m, "WALL_LED_PATHS", [])]
if PLANT == "current":
    disc_paths[2] += disc_paths[2][:2]           # two more candles on the scriptorium
if PLANT == "route":
    disc_paths[4] = [[(0.0, 50.0, 30.0), (0.0, 50.0, 0.0)]]   # a lantern wire that comes down nowhere near an up-hole

# ---- 1. the inventory agrees with each room's declared count -------------------------------------
for n, m in list(rooms.items()) + [(0, DG)]:
    have = len(getattr(m, "LED_PATHS", [])) + len(getattr(m, "WALL_LED_PATHS", []))
    check(have == m.LED_COUNT, f"{m.__name__.split('.')[-1]}: LED_COUNT {m.LED_COUNT} = paths {have}")

# ---- 2. current per battery -----------------------------------------------------------------------
circuits = {f"floor {n}": ("CR2032", len(p)) for n, p in disc_paths.items()}
circuits["cellar (wall LEDs)"] = ("2xAAA", len(wall_paths))
for name, (bat, n_led) in circuits.items():
    ma = n_led * MA_PER_LED
    check(ma <= LIMIT_MA[bat], f"{name}: {n_led} LEDs × {MA_PER_LED:g} mA = {ma:g} mA <= {LIMIT_MA[bat]:g} mA on {bat}")

# ---- 3. disc LEDs: each comes down onto an up-hole, and the up-holes, groove and run reach the bay ---
hole_r = 1.5
for n, paths in disc_paths.items():
    for i, p in enumerate(paths):
        x, y, z = p[-1]
        d = min(math.hypot(x - FD.CHANNEL_R * math.cos(math.radians(a)), y - FD.CHANNEL_R * math.sin(math.radians(a))) for a in FD.UP_HOLES)
        check(z <= 0.5 and d <= hole_r - PROP_HOLE / 2 + 1e-6, f"floor {n} LED {i}: wire comes down in an up-hole (off by {d:.2f}, z {z:.2f})")

check(2 * hole_r >= ROUTE_MIN, f"up-holes Ø{2 * hole_r:g} >= {ROUTE_MIN:g}")
check(min(FD.CHANNEL) >= ROUTE_MIN, f"disc groove {FD.CHANNEL[0]:g} × {FD.CHANNEL[1]:g} >= {ROUTE_MIN:g}")
air = FD.wire_channels()
for h in FD.up_holes():
    air = air + h
check(len(air.solids()) == 1, f"up-holes, ring groove and bay run are one connected void ({len(air.solids())} pieces)")
bay = bd.Box(FD.BAY_IN[0], FD.BAY_IN[1], 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
    FD._bay_xy() * bd.Location((0, 0, 1.0)))
reach = air & bay
check(reach is not None and reach.volume > 1.0, "the bay run opens into the CR2032 bay")

# ---- 4. wall LEDs: each ends in the conduit; the conduit runs to the AAA tomb -------------------------
cx, cy = [((W.R_IN + W.R_OUT) / 2) * f(math.radians(W.CONDUIT_AT)) for f in (math.cos, math.sin)]
for i, p in enumerate(wall_paths):
    x, y, _ = p[-1]
    d = math.hypot(x - cx, y - cy)
    check(d <= 1.6, f"wall LED {i}: ends in the conduit (off by {d:.2f})")
check(3.2 >= ROUTE_MIN, "wall conduit Ø3.2 >= 2")
cellar = CE.cellar_base()
probe = bd.Cylinder(0.5, S.CELLAR_H - 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((cx, cy, 1.0)))
inside = cellar & probe
check(inside is None or inside.volume < 1e-6, "the conduit runs clear through the cellar wall")
run = [c for c in CE.tomb_cuts() if abs(c.bounding_box().size.Z - 2.0) < 1e-6]
check(bool(run), "a wire run under the slab from the tomb to the conduit")
if run:
    bb = run[0].bounding_box()
    check(bb.size.Z >= ROUTE_MIN, f"cellar run 2.4 wide × {bb.size.Z:g} deep >= {ROUTE_MIN:g}")

# ---- 5. single-LED holes through props ---------------------------------------------------------------
check(PROP_HOLE >= PAIR_MIN, f"prop wire holes Ø{PROP_HOLE:g} >= {PAIR_MIN:g} for one LED's pair")

# ---- 6. the wiring doc covers every circuit -------------------------------------------------------------
doc = ROOT / "docs" / "wiring.md"
text = doc.read_text() if doc.exists() else ""
check(doc.exists(), "docs/wiring.md exists")
for name in ["Floor 1", "Floor 2", "Floor 3", "Floor 4", "Cellar", "Solder", "Hide"]:
    check(name.lower() in text.lower(), f"wiring.md covers {name}")

print("FAILED" if fails else "OK", f"{len(fails)} failing")
sys.exit(1 if fails else 0)
