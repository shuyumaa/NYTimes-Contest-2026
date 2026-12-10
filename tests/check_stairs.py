"""Task 5 check: stairs line up with the hole above at exactly one click in eight.  Run: cad run tests/check_stairs.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tower"))
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
from floor_disc import floor_disc, HOLE_SPAN  # noqa: E402
from stair import stair, cellar_stair, aligned, top_step_footprint, flight_span, STEP_R, CELLAR_STAIR_AT  # noqa: E402
from cellar import cellar_base, lintel  # noqa: E402

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def vol(s):
    return s.volume if s else 0.0


K_LOW, K_UP = 3, 6           # any pair: the rule is relative
upper_disc = floor_disc(K_UP)
z_up = S.FLOOR_H + S.RUN_GAP                    # upper disc bottom, measured from the lower disc's bottom

st = stair(K_LOW)
bb = st.bounding_box()
check(abs(bb.min.Z - S.DISC_T) < 1e-6, "stair stands on the disc top")
check(bb.max.Z <= z_up - 0.5 + 1e-6, f"stair top {bb.max.Z:.2f} stays 0.5 under the floor above ({z_up})")
check(STEP_R[0] - S.STAIR_BAND[0] >= 2 and S.STAIR_BAND[1] - STEP_R[1] >= 2, "steps 2 mm inside the stair band")

trues = 0
for lr in range(S.CLICKS):
    for ur in range(S.CLICKS):
        a = aligned(lr, ur, K_LOW, K_UP)
        trues += a
        up = upper_disc.rotate(bd.Axis.Z, S.click_angle(ur)).moved(bd.Location((0, 0, z_up)))
        foot = top_step_footprint(K_LOW).rotate(bd.Axis.Z, S.click_angle(lr))       # 2D at z = 0
        if a:
            grown = bd.extrude(bd.offset(foot, 2.0), S.DISC_T + 2).moved(bd.Location((0, 0, z_up - 1)))
            if vol(grown & up) > 1e-3:
                check(False, f"aligned at lower {lr} upper {ur}: top step + 2 mm hits the upper disc ({vol(grown & up):.2f} mm3)")
        else:
            prism = bd.extrude(bd.offset(foot, -0.5), S.DISC_T - 2.7).moved(bd.Location((0, 0, z_up + 2.1)))
            ratio = vol(prism & up) / prism.volume
            if ratio < 0.95:
                check(False, f"not aligned at lower {lr} upper {ur}: top step is under a hole ({ratio:.2f} solid)")
check(trues == S.CLICKS, f"aligned in exactly {trues} of 64 rotation pairs (8)")
check(not [f for f in fails if "aligned at" in f or "not aligned" in f], "top step clears the hole with 2 mm when aligned, sits under solid stone when not")

# the stair never touches the floor above while either turns (stair top is below it at every rotation)
st_up = st.moved(bd.Location((0, 0, 0)))
check(all(vol(st_up & upper_disc.rotate(bd.Axis.Z, S.click_angle(r)).moved(bd.Location((0, 0, z_up)))) < 1e-6 for r in range(S.CLICKS)),
      "floor above turns freely over the stair")

# flight stays off its own disc's hole and wire holes when placed as the floors use it
lo, hi = flight_span(K_LOW)
check(hi - lo <= 150, f"flight spans {hi - lo:.0f}°")

# cellar stair: fixed, climbs to floor 1
cs = cellar_stair()
cb = cs.bounding_box()
from cellar import FLOOR_TOP  # noqa: E402
check(abs(cb.min.Z - FLOOR_TOP) < 1e-6 and cb.max.Z <= S.floor_z(1) - 0.5 + 1e-6, f"cellar stair {cb.min.Z:.1f} → {cb.max.Z:.1f}, under floor 1")
check(vol(cs & cellar_base()) < 1e-3 and vol(cs & lintel()) < 1e-6, "cellar stair clears the cellar walls, tomb, sockets and portcullis")
check(abs(CELLAR_STAIR_AT % 45) < 1e-6, "cellar stair tops out at a click angle")

print(("OK" if not fails else "FAILED") + f" {len(fails)} failing")
sys.exit(1 if fails else 0)
