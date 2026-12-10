"""Task 3 check: floor disc, battery bay and the fixed wall section.  Run: cad run tests/check_floor.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tower"))
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
from floor_disc import floor_disc, battery_bay, bay_lid, wire_channels, SOCKET_DEPTH  # noqa: E402
from wall import wall_section  # noqa: E402

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def inside(shape, x, y, z):
    return shape.is_inside(bd.Vector(x, y, z))


disc = floor_disc(0)
# sockets: 8 recesses of Ø33 on r = SOCKET_R
socks = [f for f in disc.faces() if f.geom_type == bd.GeomType.CYLINDER and abs(2 * (f.radius or 0) - S.SOCKET_D) < 1e-3]
def axis_xy(f):
    c = f.edges().filter_by(bd.GeomType.CIRCLE)[0].arc_center
    return (round(c.X, 1), round(c.Y, 1))


centres = {axis_xy(f) for f in socks}
check(len(centres) == S.SOCKETS and all(abs(math.hypot(x, y) - S.SOCKET_R) < 0.2 for x, y in centres),
      f"8 sockets on r={S.SOCKET_R}")
# magnet skin under each socket: plastic between the magnet pocket top and the socket floor
x, y = next(iter(centres))
zs = [i * 0.05 for i in range(0, 140)]
solid = [z for z in zs if inside(disc, x, y, z)]
skin = (max(solid) - min(solid) + 0.05) if solid else 0
check(0.8 - 0.06 <= skin <= 1.0 + 0.06, f"socket magnet skin {skin:.2f} mm (0.8–1.0)")
# disc runs inside the wall
wall = wall_section(1)
gap = (S.WALL_OD / 2 - S.WALL_T) - disc.bounding_box().max.X
check(gap >= 1.5, f"disc clears the wall by {gap:.2f} mm")
check(not (disc.moved(bd.Location((0, 0, S.RUN_GAP))) & wall) or (disc.moved(bd.Location((0, 0, S.RUN_GAP))) & wall).volume < 1e-6, "disc and wall do not touch")
# open front: 90° centred on -Y
r_mid, z_mid = S.WALL_OD / 2 - S.WALL_T / 2, S.WALL_H / 2


def wall_at(deg):
    a = math.radians(deg)
    return inside(wall, r_mid * math.cos(a), r_mid * math.sin(a), z_mid)


check(not wall_at(S.OPEN_DIR_DEG) and not wall_at(S.OPEN_DIR_DEG - 44) and not wall_at(S.OPEN_DIR_DEG + 44),
      "open across ±44° of -Y")
check(wall_at(S.OPEN_DIR_DEG - 47) and wall_at(S.OPEN_DIR_DEG + 47) and wall_at(90), "wall at ±47° and at the back")
# inside height
check(S.WALL_H - S.DISC_T >= S.CLEAR_H, f"inside height {S.WALL_H - S.DISC_T} ≥ {S.CLEAR_H}")
# battery: the lid drops 20 mm straight down clear of the disc and the bay
bay, lid = battery_bay(), bay_lid()
moved = lid.moved(bd.Location((0, 0, -20)))
hit = sum(((moved & p).volume if (moved & p) else 0) for p in (disc, bay))
check(hit < 1e-6, "battery lid drops 20 mm clear")
# wire channels never on the top face (the camera side)
check(wire_channels().bounding_box().max.Z <= 2.0 + 1e-6, "wire channels only on the underside")
check(SOCKET_DEPTH >= 1.5, "sockets deep enough to hold a base")

print("FAILED" if fails else "OK", f"{len(fails)} failing")
sys.exit(1 if fails else 0)
