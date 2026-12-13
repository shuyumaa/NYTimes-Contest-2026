"""Do Sean's figures fit the tower they stand in?  Run: cad run tests/check_figure_fit.py

The figures are Sean's to design (docs/characters.md). What this checks is the promise the
portraits make: the fit table there gives each figure a tallest height and a widest width, and
this measures the real free space above every socket of every floor (with the floor above at all
eight clicks), above the four cellar start spaces, and over the throne seat. A figure that keeps
to its row of the table will fit wherever the game can put it.
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tower"))
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
import cellar as CEL  # noqa: E402

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


PITCH = S.FLOOR_H + S.RUN_GAP
UP = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)


def load(name):
    return list(bd.import_step(str(ROOT / "exports" / "rooms" / f"{name}.step")).children)


def hits(obst, shape):
    cb = shape.bounding_box()
    for o in obst:
        ob = o.bounding_box()
        if (ob.max.X < cb.min.X or ob.min.X > cb.max.X or ob.max.Y < cb.min.Y or ob.min.Y > cb.max.Y
                or ob.max.Z < cb.min.Z or ob.min.Z > cb.max.Z):
            continue
        v = o & shape
        if v is not None and v.volume > 0.05:
            return o.label
    return None


def col(x, y, z0, r, h):
    return bd.Cylinder(r, h, align=UP).moved(bd.Location((x, y, z0)))


def free_height(obst, x, y, z0, hmax):
    if not hits(obst, col(x, y, z0, S.PIECE_BASE_D / 2, hmax)):
        return hmax
    lo, hi = 2.0, hmax
    while hi - lo > 0.25:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if hits(obst, col(x, y, z0, S.PIECE_BASE_D / 2, m)) else (m, hi)
    return lo


def free_radius(obst, x, y, z0, h, r0=16.0, r1=40.0):
    lo, hi = r0, r1
    while hi - lo > 0.25:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if hits(obst, col(x, y, z0, m, h)) else (m, hi)
    return lo


# ---- measure the tower ----------------------------------------------------------------------------
socket_xy = [(S.SOCKET_R * math.cos(math.radians(22.5 + 45 * k)), S.SOCKET_R * math.sin(math.radians(22.5 + 45 * k)))
             for k in range(S.SOCKETS)]
floor_h, floor_r = [], []
for n in (1, 2, 3, 4):
    parts = load(f"floor{n}")
    obst = [p for p in parts if "disc" not in (p.label or "")]
    if n < 4:
        above = next(p for p in load(f"floor{n + 1}") if "disc" in (p.label or ""))
        obst += [above.rotate(bd.Axis.Z, 45 * j).moved(bd.Location((0, 0, PITCH))) for j in range(8)]
    top = S.DISC_T + 0.05                       # figures stand in 2 mm recesses; above the disc top is what can clash
    for x, y in socket_xy:
        floor_h.append(free_height(obst, x, y, top, 84.0) + 2.0)    # + the 2 mm the base sits below the disc top
        floor_r.append(free_radius(obst, x, y, top, 80.0))

parts = load("cellar_dressed")
disc1 = next(p for p in load("floor1") if "disc" in (p.label or ""))
obst = parts + [disc1.rotate(bd.Axis.Z, 45 * j).moved(bd.Location((0, 0, S.floor_z(1)))) for j in range(8)]
cellar_h, cellar_r = [], []
for a in CEL.START_ANG:
    x, y = CEL.START_R * math.cos(math.radians(a)), CEL.START_R * math.sin(math.radians(a))
    cellar_h.append(free_height(obst, x, y, CEL.FLOOR_TOP + 0.05, 60.0) + 2.0)
    cellar_r.append(free_radius(obst, x, y, CEL.FLOOR_TOP + 0.05, CEL.PIECE_MAX_H - 2.0))

throne = next(p for p in parts if p.label == "throne")
sys.path.insert(0, str(ROOT / "tower" / "rooms"))
import dungeon as DG  # noqa: E402
tx, ty, _ = DG.THRONE_AT
seat_r = free_radius([throne], tx, ty, DG.SEAT_H + 0.05, 140.0, 20.0, 45.0)

FLOOR_TALL = min(floor_h) - 1.0                 # keep 1 mm under the floor above
FLOOR_WIDE = 2 * min(floor_r)
CELLAR_TALL = min(cellar_h) - 1.0
CELLAR_WIDE = 2 * min(cellar_r)
SEAT_WIDE = 2 * seat_r
print(f"measured: floors {FLOOR_TALL:.1f} tall x {FLOOR_WIDE:.1f} wide; cellar {CELLAR_TALL:.1f} x {CELLAR_WIDE:.1f}; "
      f"throne column {SEAT_WIDE:.1f} wide")

check(CEL.PIECE_MAX_H <= CELLAR_TALL, f"cellar limit PIECE_MAX_H {CEL.PIECE_MAX_H} clears floor 1 ({CELLAR_TALL:.1f})")
check(S.BOSS_BASE_D + 2 * S.FIT["rotate"] <= SEAT_WIDE, "the Ø60 Seer base drops between the throne's arms")

# ---- the promise: the fit table in docs/characters.md ---------------------------------------------
doc = (ROOT / "docs" / "characters.md").read_text()
rows = re.findall(r"^\|\s*(The [^|]+?)\s*\|\s*([^|]+?)\s*\|\s*Ø(\d+)[^|]*\|\s*(\d+(?:\.\d+)?) mm\s*\|\s*(\d+(?:\.\d+)?) mm\s*\|",
                  doc, re.M)
table = {name: (where.lower(), int(base), float(tall), float(wide)) for name, where, base, tall, wide in rows}
need = ["The Faceless Seer", "The Apprentice", "The Blank Piece", "The Echo Wisps", "The Echo Smith", "The Archivist",
        "The Obscura Keeper"]
check(all(n in table for n in need), f"fit table names all seven figures (found {sorted(table)})")
for name, (where, base, tall, wide) in table.items():
    if "throne" in where:
        check(base == S.BOSS_BASE_D, f"{name}: base Ø{base} = BOSS_BASE_D")
        check(wide <= SEAT_WIDE, f"{name}: {wide} mm wide fits the throne column ({SEAT_WIDE:.1f})")
        continue
    check(base == S.PIECE_BASE_D, f"{name}: base Ø{base} = PIECE_BASE_D")
    check(wide <= min(FLOOR_WIDE, CELLAR_WIDE), f"{name}: {wide} mm wide fits every socket ({min(FLOOR_WIDE, CELLAR_WIDE):.1f})")
    check(wide <= 2 * (S.SOCKET_R * math.sin(math.radians(22.5))) - 2, f"{name}: {wide} mm wide clears a figure on the next socket")
    lim = CEL.PIECE_MAX_H if "cellar" in where else FLOOR_TALL
    check(tall <= lim, f"{name}: {tall} mm tall fits where it stands ({where}: {lim:.1f})")

check(not re.search(r"\b(the|its|a) lift\b", doc, re.I), "characters.md no longer puts the Seer on a lift")

if fails:
    print(f"FAILED {len(fails)} failing")
    sys.exit(1)
print("OK 0 failing")
