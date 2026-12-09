"""Task 4 check: the Dungeon cellar.  Run: cad run tests/check_cellar.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tower"))
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
import hub as H  # noqa: E402
from cellar import cellar_base, lintel, bay_lid_aaa, SPINDLE_HOLE, START_R, FLOOR_TOP, PIECE_MAX_H  # noqa: E402
from floor_disc import floor_disc, battery_bay  # noqa: E402

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def overlap(a, b):
    i = a & b
    return i.volume if i else 0.0


base = cellar_base()
bb = base.bounding_box()
check(bb.size.X <= S.BED[0] and bb.size.Y <= S.BED[1] and bb.size.Z <= S.BED[2], f"fits the bed: {bb.size.X:.1f} × {bb.size.Y:.1f} × {bb.size.Z:.1f}")
check(abs(bb.max.Z - S.CELLAR_H) < 0.01, f"cellar is {bb.max.Z:.2f} tall (CELLAR_H {S.CELLAR_H})")

# spindle socket: the Ø8 press-fit bore, its depth and its axis
bores = [f for f in base.faces() if f.geom_type == bd.GeomType.CYLINDER and abs(2 * (f.radius or 0) - SPINDLE_HOLE) < 1e-3]
check(len(bores) >= 1, f"spindle bore Ø{SPINDLE_HOLE} present")
if bores:
    zb = [f.bounding_box() for f in bores]
    depth = max(b.max.Z for b in zb) - min(b.min.Z for b in zb)
    check(depth >= 30, f"spindle socket {depth:.1f} mm deep (≥ 30)")
    ax = bores[0].axis_of_rotation if hasattr(bores[0], "axis_of_rotation") else None
    d = ax.direction if ax else (bores[0].normal_at(bores[0].center()).cross(bd.Vector(1, 0, 0)))
    tilt = math.degrees(math.acos(min(1.0, abs(d.normalized().Z)))) if ax else 0.0
    check(ax is not None and tilt <= 0.2, f"spindle axis tilt {tilt:.3f}° (≤ 0.2)")
    c = bores[0].edges().filter_by(bd.GeomType.CIRCLE)[0].arc_center
    check(math.hypot(c.X, c.Y) < 0.01, "spindle on the tower axis")
    top = max(b.max.Z for b in zb)
    check(abs(top - (S.floor_z(1) - H.HUB_H)) < 0.01, f"newel top at {top:.2f} meets floor 1's hub")

# grub screw: a Ø4 insert hole reaches the bore
grub = [f for f in base.faces() if f.geom_type == bd.GeomType.CYLINDER and abs(2 * (f.radius or 0) - 4.0) < 1e-3
        and abs(f.axis_of_rotation.direction.Z) < 1e-3 and f.bounding_box().min.X < -SPINDLE_HOLE / 2 + 0.5]
check(len(grub) >= 1, "horizontal M3 grub insert hole into the spindle socket")

# start spaces: 4 sockets of Ø33
socks = [f for f in base.faces() if f.geom_type == bd.GeomType.CYLINDER and abs(2 * (f.radius or 0) - S.SOCKET_D) < 1e-3]
centres = {(round(e.arc_center.X, 1), round(e.arc_center.Y, 1))
           for f in socks for e in f.edges().filter_by(bd.GeomType.CIRCLE)[:1]}
check(len(centres) == 4, f"start sockets = {len(centres)} (4)")
check(all(abs(math.hypot(x, y) - START_R) < 0.2 for x, y in centres), f"start sockets on r = {START_R}")
check(all(y > 0 for _, y in centres), "start sockets at the back, seen through the open front")

# heroes fit under floor 1: piece top below the disc, and clear of floor 1's swinging battery bay
socket_floor = FLOOR_TOP - 2.0
check(socket_floor + PIECE_MAX_H < S.floor_z(1), f"a {PIECE_MAX_H} mm hero stands {S.floor_z(1) - socket_floor - PIECE_MAX_H:.1f} mm under floor 1")
bay = battery_bay().moved(bd.Location((0, 0, S.floor_z(1))))
far = max(math.hypot(v.X, v.Y) for v in bay.vertices())
check(far + 2 < START_R - S.PIECE_BASE_D / 2, f"floor 1's bay sweeps r ≤ {far:.1f}, pieces start at r {START_R - S.PIECE_BASE_D / 2:.1f}")

# floor 1 turns without touching the cellar (every click)
disc = floor_disc(0).moved(bd.Location((0, 0, S.floor_z(1))))
lin = lintel()
worst = max(overlap(disc.rotate(bd.Axis.Z, S.click_angle(k)), base) + overlap(disc.rotate(bd.Axis.Z, S.click_angle(k)), lin)
            for k in range(S.CLICKS))
check(worst < 1e-6, "floor 1 clears the cellar and the portcullis at all 8 clicks")
check(overlap(lin, base) < 1e-6, "portcullis lintel sits in its slots without clashing")
check(overlap(bay_lid_aaa(), base) < 1e-6, "AAA bay lid fits under the base")

# felt: flat underside where the felt ring goes (a recess there would be a 44 mm bridge on the bed)
check(all(base.is_inside(bd.Vector(r * math.cos(a), r * math.sin(a), 0.3)) for r in (25, 45, 60) for a in (0.3, 2.0, 4.4)),
      "flat underside for the felt ring")

print(("OK" if not fails else "FAILED") + f" {len(fails)} failing")
sys.exit(1 if fails else 0)
