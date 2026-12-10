"""The roof: the crown of the tower, which lifts off for top-down shots (Task 7).

It is the crenellated parapet the Battlements never finished: a corbelled course on the wall top,
then merlons and embrasures set out by hand, with a gap at the back where the masons stopped and
a block they left on the wall. It sits on three Ø4 wooden dowels glued into wall 4's top dowel
holes (5 mm proud), so it prints flat with no pegs of its own. Coordinates are floor 4's (its disc
underside at z 0).

Check: cad run tests/check_rooms_34.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build123d as bd  # noqa: E402
from cad import model  # noqa: E402

import spec as S  # noqa: E402
import wall as W  # noqa: E402

Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
WALL_TOP = -S.RUN_GAP + S.WALL_H           # 90: wall 4's top, in floor 4's coordinates
TOP = WALL_TOP + S.ROOF_H                  # 115
R_PARAPET = 121.5                          # Ø243: fits the 246 bed
COURSE = (WALL_TOP + 6.0, WALL_TOP + 9.5)  # corbel course: the 45° underside starts, the walk level
A0 = W.START                               # 315 ...
A1 = W.START + W.SPAN                      # ... round to 585 (225°)
DOWEL = (2.0, 4.5, 5.0)                    # radius, depth in the wall, proud of it
DOWEL_HOLE = (2.2, 5.5)

# Along the parapet from the right jamb (315°), in mm of the outer face: ("m", width, drop) a merlon
# (drop = how far below the full height it stops), ("e", width) an embrasure, ("gap", width) unbuilt.
RUN = [
    ("m", 11, 0), ("e", 6), ("m", 10, 0), ("e", 5.5), ("m", 12, 0), ("e", 6), ("m", 10.5, 0), ("e", 6),
    ("m", 11, 0), ("e", 5), ("m", 11.5, 0), ("e", 6.5), ("m", 10, 0), ("e", 6), ("m", 12, 0), ("e", 5.5),
    ("m", 11, 0), ("e", 6), ("m", 10, 0), ("e", 6), ("m", 11, 0), ("e", 5.5), ("m", 10.5, 0), ("e", 6),
    ("m", 11, 0), ("e", 6), ("m", 9.5, 2.5), ("e", 6), ("m", 10, 6.0), ("gap", 34), ("m", 9, 9.5), ("e", 7),
    ("m", 10.5, 4.0), ("e", 6), ("m", 11, 0), ("e", 6), ("m", 10, 0), ("e", 5.5), ("m", 12, 0), ("e", 6),
    ("m", 10.5, 0), ("e", 6), ("m", 11, 0), ("e", 5), ("m", 11.5, 0), ("e", 6.5), ("m", 10, 0), ("e", 6),
    ("m", 12, 0), ("e", 5.5), ("m", 11, 0), ("e", 6), ("m", 10, 0), ("e", 6), ("m", 11, 0), ("e", 5.5),
    ("m", 10.5, 0), ("e", 6), ("m", 11, 0), ("e", 6), ("m", 10, 0), ("e", 6),
]
SLITS = {4, 11, 19, 27}
BED_JOINT = 0.55                           # fraction of a merlon's height where its stones meet (outer face)
HEAD_JOINTS = {2, 6, 9, 13, 17, 22, 25, 30, 33}   # merlons whose upper stone is two stones                    # merlons (by count) with an arrow slit
LOOSE_BLOCK = (6.0, 3.6)                   # the block left on the walk: extra degrees past the gap start, its size


def _deg(mm):
    return math.degrees(mm / R_PARAPET)


def _band(r0, r1, a0, a1, z0, z1):
    prof = bd.make_face(bd.Polyline((r0, 0, z0), (r1, 0, z0), (r1, 0, z1), (r0, 0, z1), close=True))
    return bd.revolve(prof, bd.Axis.Z, a1 - a0).rotate(bd.Axis.Z, a0)


def course():
    """Sits on the wall top: straight up the wall's line, then corbelled out at 45° to the parapet."""
    z0, zw = WALL_TOP, COURSE[1]
    prof = [(W.R_IN, z0), (W.R_OUT, z0), (W.R_OUT, COURSE[0]), (R_PARAPET, COURSE[0] + R_PARAPET - W.R_OUT),
            (R_PARAPET, zw), (W.R_IN, zw)]
    c = bd.revolve(bd.make_face(bd.Polyline(*[(r, 0, z) for r, z in prof], close=True)), bd.Axis.Z, A1 - A0).rotate(bd.Axis.Z, A0)
    c -= _band(R_PARAPET - 0.5, R_PARAPET + 1, A0 - 1, A1 + 1, COURSE[1] - 1.6, COURSE[1] - 0.8)  # the course's top joint
    return c


def merlons():
    out, loose = [], None
    a = A0
    n = 0
    sum_mm = sum(w[1] for w in RUN)
    scale = (A1 - A0) / _deg(sum_mm)                           # the table is stretched to land on the far jamb
    for item in RUN:
        kind, w = item[0], item[1] * scale
        span = _deg(w)
        if kind == "m":
            n += 1
            top = TOP - item[2]
            m = _band(W.R_IN + 1.0, R_PARAPET, a, a + span, COURSE[1], top)
            zj = COURSE[1] + (top - COURSE[1]) * BED_JOINT
            m -= _band(R_PARAPET - 0.5, R_PARAPET + 1, a - 1, a + span + 1, zj - 0.4, zj + 0.4)      # bed joint
            if n in HEAD_JOINTS:
                hj = a + span * 0.45
                m -= _band(R_PARAPET - 0.5, R_PARAPET + 1, hj - 0.2, hj + 0.2, zj, top + 1)
            if n in SLITS:
                mid = a + span / 2
                slit = bd.Box(14, 1.4, 8.0, align=Z).moved(bd.Location((R_PARAPET - 4, 0, COURSE[1] + 4.0))).rotate(bd.Axis.Z, mid)
                m -= slit
            out.append(m)
        elif kind == "gap" and loose is None:
            la = a + LOOSE_BLOCK[0]
            s = LOOSE_BLOCK[1]
            loose = bd.Box(s * 2, s, s, align=Z).moved(bd.Location(((W.R_IN + R_PARAPET) / 2, 0, COURSE[1]))).rotate(bd.Axis.Z, la + 3.0)
        a += span
    return out, loose


def roof():
    c = course()
    ms, loose = merlons()
    for m in ms:
        c += m
    c += loose
    for d in W.DOWELS:
        c -= bd.Cylinder(DOWEL_HOLE[0], DOWEL_HOLE[1], align=Z).moved(bd.Location(((W.R_IN + W.R_OUT) / 2, 0, WALL_TOP - 0.01))).rotate(bd.Axis.Z, d)
    c.label, c.color = "roof crown", W.CHARCOAL
    return c


def pegs():
    out = []
    for d in W.DOWELS:
        p = bd.Cylinder(DOWEL[0], DOWEL[1] + DOWEL[2], align=Z).moved(bd.Location(((W.R_IN + W.R_OUT) / 2, 0, WALL_TOP - DOWEL[1]))).rotate(bd.Axis.Z, d)
        p.label, p.color = "roof dowel", "#c9a97a"
        out.append(p)
    return out


@model
def roof_01_course():
    return course()


@model
def roof_model():
    return bd.Compound(children=[roof()] + pegs())


@model
def roof_print():
    return roof().moved(bd.Location((0, 0, -WALL_TOP)))


if __name__ == "__main__":
    roof_01_course()
    roof_model()
    roof_print()
