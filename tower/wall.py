"""The fixed stone wall (Task 3): one 90.5 mm section per floor, stacked on dowels.

The floors turn inside it; its 90° opening always faces the camera (-Y). Stones are laid by hand:
every course below is a list of stone lengths in mm along the outer face, the way a mason would
chalk them out. No pattern generator, no repeats. A few stones have chipped corners.
Prints upright. Check: cad model dfm "$ID" --process printing --technology fdm --material pla
"""
import math
import build123d as bd
from cad import model

import spec as S

CHARCOAL = "#4a4a4c"            # PLA Matte Charcoal, never pure black
R_OUT = S.WALL_OD / 2           # 120
R_IN = R_OUT - S.WALL_T         # 112
START = S.OPEN_DIR_DEG + S.OPEN_DEG / 2      # wall runs CCW from 315° ...
SPAN = 360 - S.OPEN_DEG                       # ... for 270°
JOINT_W, JOINT_D = 1.0, 0.6     # mortar groove width and depth
Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)

# Course heights, bottom to top (sum = one floor pitch, 90.5 mm).
COURSES = [14.5, 16.0, 13.0, 17.0, 15.0, 15.0]

# Stone lengths along the outer face, course by course. The last stone takes what is left.
STONES = [
    [34, 41, 27, 38, 45, 30, 36, 29, 43, 33, 40, 26, 37, 44, 31],
    [18, 39, 44, 28, 35, 42, 31, 37, 26, 46, 33, 29, 41, 36, 30, 24],
    [26, 33, 47, 30, 38, 25, 42, 35, 28, 44, 32, 39, 27, 45, 34],
    [40, 29, 36, 43, 27, 38, 34, 46, 30, 37, 25, 41, 33, 39, 28],
    [22, 37, 31, 45, 34, 28, 40, 36, 43, 26, 38, 32, 44, 29, 35],
    [35, 27, 42, 33, 39, 30, 46, 28, 37, 41, 25, 36, 44, 31, 34],
]
# Chipped corners: (course, stone, corner) on the outer face.
CHIPS = [(0, 4, "tl"), (1, 9, "br"), (2, 2, "tr"), (3, 7, "bl"), (4, 12, "tl"), (5, 6, "br"), (3, 1, "tr")]
# Stones on the inside face set 0.4 mm deeper than their neighbours (weathered, hand-set): (course, stone).
SUNK = [(0, 6), (1, 2), (1, 11), (2, 8), (3, 4), (3, 13), (4, 1), (4, 9), (5, 5), (5, 12)]
# The inside face is laid by the same mason from the top course down, so it doesn't mirror the outside.
INNER_ORDER = [5, 3, 4, 1, 2, 0]

DOWELS = (0.0, 90.0, 180.0)     # Ø4 dowel holes, top and bottom
CONDUIT_AT = 135.0              # hidden Ø3.2 wire conduit through every section
TAPS = {0: (33.0,), 3: (52.5,)}  # 0 = the cellar. Ø1.6 holes from the inner face into the conduit, by section: height above its foot


def _deg(s, r):
    return START + math.degrees(s / r)


def _course_z():
    z, out = 0.0, []
    for h in COURSES:
        out.append((z, h))
        z += h
    return out


def shell():
    ring = bd.Cylinder(R_OUT, S.WALL_H, align=Z) - bd.Cylinder(R_IN, S.WALL_H, align=Z)
    gap = bd.extrude(bd.make_face(bd.Polyline(
        (0, 0), *[(200 * math.cos(math.radians(S.OPEN_DIR_DEG + t)), 200 * math.sin(math.radians(S.OPEN_DIR_DEG + t)))
                  for t in (-S.OPEN_DEG / 2, 0, S.OPEN_DEG / 2)], close=True)), S.WALL_H)
    return ring - gap


def _vertical_joint(r, deg, z0, h):
    b = bd.Box(2 * JOINT_D, JOINT_W, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((r, 0, z0)))
    return b.rotate(bd.Axis.Z, deg)


def bed_joints():
    """Horizontal mortar lines between courses, both faces."""
    cuts = []
    # Raked V joints: 45° flanks print with no overhang and catch a raking light on camera.
    for z0, _ in _course_z()[1:]:
        for r, inward in ((R_OUT, -1), (R_IN, 1)):
            tip, lip = r + inward * JOINT_D, r - inward * 0.3
            v = bd.make_face(bd.Polyline((lip, 0, z0 - JOINT_D - 0.3), (tip, 0, z0), (lip, 0, z0 + JOINT_D + 0.3), close=True))
            cuts.append(bd.revolve(v, bd.Axis.Z, 360))
    return cuts


def head_joints():
    """Vertical joints between stones, from the hand-laid table."""
    cuts = []
    zs = _course_z()
    arc_out = math.radians(SPAN) * R_OUT
    for face_r, order in ((R_OUT, range(len(COURSES))), (R_IN, INNER_ORDER)):
        scale = face_r / R_OUT
        for c, src in enumerate(order):
            z0, h = zs[c]
            s = 0.0
            for length in STONES[src]:
                s += length * scale
                if s < arc_out * scale - 4:
                    cuts.append(_vertical_joint(face_r, _deg(s, face_r), z0, h))
    return cuts


def sunk_stones():
    """Inner-face stones pressed back 0.4 mm: a thin curved slab cut over the stone's span."""
    cuts, zs = [], _course_z()
    for c, i in SUNK:
        src = INNER_ORDER[c]
        z0, h = zs[c]
        scale = R_IN / R_OUT
        s0 = sum(STONES[src][:i]) * scale
        s1 = s0 + STONES[src][i] * scale
        a0, a1 = _deg(s0, R_IN), _deg(s1, R_IN)
        ring = bd.Cylinder(R_IN + 0.4, h, align=Z) - bd.Cylinder(R_IN - 1, h, align=Z)
        wedge = bd.extrude(bd.make_face(bd.Polyline((0, 0), *[(200 * math.cos(math.radians(a)), 200 * math.sin(math.radians(a)))
                                                         for a in (a0, (a0 + a1) / 2, a1)], close=True)), h)
        cuts.append((ring & wedge).moved(bd.Location((0, 0, z0))))   # edges fall inside the joints: no slivers
    return cuts


def chips():
    cuts, zs = [], _course_z()
    for c, i, corner in CHIPS:
        z0, h = zs[c]
        s = sum(STONES[c][:i]) + (STONES[c][i] if corner[1] == "r" else 0)
        z = z0 + (h if corner[0] == "t" else 0)
        nub = bd.Box(1.6, 4.2, 4.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).rotate(bd.Axis.X, 45)
        cuts.append(nub.moved(bd.Location((R_OUT, 0, z))).rotate(bd.Axis.Z, _deg(s, R_OUT)))
    return cuts


def fixings():
    cuts = []
    for a in DOWELS:
        for z, al in ((0, bd.Align.MIN), (S.WALL_H, bd.Align.MAX)):
            cuts.append(bd.Cylinder(2.15, 6, align=(bd.Align.CENTER, bd.Align.CENTER, al)).moved(
                bd.Location(((R_IN + R_OUT) / 2, 0, z))).rotate(bd.Axis.Z, a))
    cuts.append(bd.Cylinder(1.6, S.WALL_H, align=Z).moved(bd.Location(((R_IN + R_OUT) / 2, 0, 0))).rotate(bd.Axis.Z, CONDUIT_AT))
    return cuts


def taps(n: int, r_from: float = R_IN - 0.5):
    """A wall prop's LED wire goes straight back through the face into the conduit."""
    mid = (R_IN + R_OUT) / 2 + 0.5
    return [bd.Cylinder(0.8, mid - r_from, rotation=(0, 90, 0)).moved(bd.Location(((mid + r_from) / 2, 0, z))).rotate(bd.Axis.Z, CONDUIT_AT)
            for z in TAPS.get(n, ())]


def wall_section(n: int, texture: str = "ashlar") -> bd.Part:
    w = shell()
    w = bd.chamfer(w.edges().filter_by(bd.GeomType.CIRCLE).group_by(bd.Axis.Z)[-1], 0.6)   # top edges
    w -= bd.Compound(children=bed_joints() + head_joints() + sunk_stones() + chips() + fixings() + taps(n))
    w.label, w.color = f"wall {n}", CHARCOAL
    return w


@model
def wall_00_elevation():
    """The mason's chalk drawing: the outer face unrolled flat, every stone from the table."""
    stones, arc = [], math.radians(SPAN) * R_OUT
    for (z0, h), row in zip(_course_z(), STONES):
        s = 0.0
        for i, length in enumerate(row + [None]):
            w = (arc - s) if length is None else length
            if w <= 1:
                break
            stones.append(bd.Rectangle(w - JOINT_W, h - JOINT_W, align=(bd.Align.MIN, bd.Align.MIN)).moved(
                bd.Location((s + JOINT_W / 2, z0 + JOINT_W / 2))))
            s += w
    f = bd.Compound(children=[st.rotate(bd.Axis.X, 90) for st in stones])
    f.label, f.color = "stone layout", CHARCOAL
    return f


@model
def wall_01_shell():
    w = shell()
    w.label, w.color = "wall", CHARCOAL
    return w


@model
def wall_02_courses():
    w = shell() - bd.Compound(children=bed_joints())
    w.label, w.color = "wall", CHARCOAL
    return w


@model
def wall_03_stones():
    w = shell() - bd.Compound(children=bed_joints() + head_joints())
    w.label, w.color = "wall", CHARCOAL
    return w


@model
def wall_test():
    return wall_section(1)


@model
def wall_floor3_tapped():
    """Floor 3's section: the plain section plus the lens tap at z 52.5."""
    return wall_section(3)


if __name__ == "__main__":
    wall_00_elevation()
    wall_01_shell()
    wall_02_courses()
    wall_03_stones()
    wall_test()
    wall_floor3_tapped()
