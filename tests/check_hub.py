"""Task 2 check: bearing hub, collar and click positions.  Run: cad run tests/check_hub.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tower"))
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
from hub import hub_body, collar, HUB_H, COLLAR_FLOOR1_H  # noqa: E402

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def cyl_diams(shape):
    return sorted({round(2 * f.radius, 3) for f in shape.faces() if f.geom_type == bd.GeomType.CYLINDER})


hub = hub_body()
d = cyl_diams(hub)
pocket = 22.0 - 2 * S.FIT["press"]
check(any(abs(x - pocket) <= 0.02 for x in d), f"bearing pocket Ø{pocket:.2f} in {d}")
check(6.2 in d, "click magnet pocket Ø6.2")
mag_faces = [f for f in hub.faces() if f.geom_type == bd.GeomType.CYLINDER and abs(2 * f.radius - 6.2) < 1e-3]
check(len({(round(f.center().X, 1), round(f.center().Y, 1)) for f in mag_faces}) == S.CLICKS, "8 click magnets")
check(all(abs((bd.BoundBox if False else f.bounding_box()).size.Z - 3.2) < 0.01 for f in mag_faces), "magnet pockets 3.2 deep")

c = collar(COLLAR_FLOOR1_H)
check(round(S.SPINDLE_D + 2 * S.FIT["rotate"], 3) in cyl_diams(c), f"collar bore 8.5 in {cyl_diams(c)}")

# exact interference: hub (with a 608 stand-in) + collar + spindle, at every click angle
spindle = bd.Cylinder(S.SPINDLE_D / 2, 200)
bearing = bd.Cylinder(11.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)) - bd.Cylinder(4.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
c_top = c.bounding_box().max.Z
for k in range(S.CLICKS):
    h = hub.rotate(bd.Axis.Z, S.click_angle(k)).moved(bd.Location((0, 0, c_top)))
    b = bearing.moved(bd.Location((0, 0, c_top)))
    bad = 0.0
    for a, bb in ((h, c), (h, spindle), (c, spindle), (b, c)):
        bad += (a & bb).volume if (a & bb) else 0.0
    check(bad < 1e-6, f"no overlap at click {k} ({bad:.4f} mm3)")

print("FAILED" if fails else "OK", f"{len(fails)} failing")
sys.exit(1 if fails else 0)
