"""The Dungeon: the fixed cellar the whole tower stands on.

A Ø240 drum, 50 mm tall, printed in one piece in PLA Matte Charcoal:
- a stone floor slab with the heroes' 4 start spaces at the back, where the lens sees them;
- the newel, a stone column on the tower axis that holds the steel spindle (press fit, M3 grub)
  and carries floor 1's click magnet (it replaces floor 1's separate collar);
- 270° of rough dungeon wall that the outer wall sections stack on (same dowels, same conduit);
- a stone tomb at the back-left that hides the 2×AAA holder, opened from below;
- a flat underside for a felt ring (r 20–64).
The portcullis lintel is its own small part, printed flat on its back, dropped into two slots.

Check: cad run tests/check_cellar.py ; cad model dfm "$ID" --process printing --technology fdm
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build123d as bd  # noqa: E402
from cad import model  # noqa: E402

import spec as S  # noqa: E402
import hub as H  # noqa: E402
import wall as W  # noqa: E402
from floor_disc import _socket_recess  # noqa: E402

CHARCOAL = W.CHARCOAL
IRON = "#3b3936"
Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)

FLOOR_TOP = 5.0                        # dungeon floor; heroes stand 2 mm lower, in their sockets
PIECE_MAX_H = 46.0                     # tallest piece that starts here (Apprentice ~45, Blank Piece ~45)
NEWEL_TOP = S.floor_z(1) - H.HUB_H     # 38.5: touches floor 1's bearing race, like a collar would
NEWEL_R = 15.0
PLINTH = (20.0, 3.0)                   # the newel's stone foot
SPINDLE_HOLE = S.SPINDLE_D + S.FIT["press"] + S.PLA_ADJ   # 8.05
SPINDLE_BOTTOM = 3.0                   # 35.5 mm of grip
GRUB_Z, GRUB_AT = 20.0, 180.0
NEWEL_COURSES = (16.8, 22.3)           # bed joints on the newel's drum, by eye: it is a stack of stones          # M3 insert, on the side away from the camera

# The heroes' start spaces, set by hand along the back wall (clear of floor 1's swinging bay).
START_R = 86.0
START_ANG = (54.0, 79.0, 105.0, 128.0)
START_MAG = (5.2, 2.2)                 # a 5×2 magnet: the 6×3 is too tall for this thin floor

# The tomb that hides the 2×AAA holder (switched box ~61 × 28 × 15).
AAA_IN = (63.0, 30.0, 17.0)
TOMB = (77.0, 34.0, 19.0)
TOMB_R, TOMB_AT = 88.0, 170.0
TOMB_CRACK = [(-30.0, 4.0), (-21.0, 1.5), (-14.5, 5.0), (-6.0, -2.5), (3.0, -1.0), (9.5, -5.5)]   # across the lid panel
LID_T = 1.6
FELT_R = (20.0, 64.0)                  # felt ring stuck flat underneath (no recess: it would be a 44 mm bridge on the bed)

# Rough dungeon blocks, bigger than the tower's ashlar. Laid by hand, course by course.
COURSES = [13.5, 11.0, 14.5, 11.0]
STONES = [
    [52, 38, 61, 44, 57, 40, 49, 63, 36, 55, 47, 23],
    [27, 58, 46, 39, 62, 51, 35, 57, 44, 60, 41, 45],
    [44, 36, 55, 63, 38, 49, 58, 42, 53, 37, 61, 29],
    [60, 45, 33, 52, 48, 64, 39, 56, 43, 50, 35, 40],
]
INNER_ORDER = [2, 0, 3, 1]
CHIPS = [(0, 3, "tr"), (1, 7, "tl"), (2, 1, "br"), (3, 5, "tl"), (2, 9, "tr")]

# Floor slabs, chalked out by hand: three long joints across the room, then short cross joints
# between them. A cross joint is (x where it starts, on which line, x where it ends, on which line);
# "S"/"N" run off the front/back edge. Ends land on the long joint's centreline: no slivers.
LONG_JOINTS = [((-110, -38), (110, -31)), ((-110, 24), (110, 31)), ((-110, 74), (110, 69))]
CROSS_JOINTS = [
    (-62, "S", -58, 0), (7, "S", 12, 0), (66, "S", 61, 0),
    (-88, 0, -84, 1), (-31, 0, -27, 1), (38, 0, 44, 1), (90, 0, 86, 1),
    (-70, 1, -66, 2), (-5, 1, -8, 2), (57, 1, 53, 2),
    (-40, 2, -36, "N"), (22, 2, 25, "N"), (80, 2, 77, "N"),
]


def _on(line, x):
    if line in ("S", "N"):
        return (x, -112.0 if line == "S" else 112.0)
    (x0, y0), (x1, y1) = LONG_JOINTS[line]
    return (x, y0 + (y1 - y0) * (x - x0) / (x1 - x0))


FLOOR_JOINTS = LONG_JOINTS + [(_on(la, xa), _on(lb, xb)) for xa, la, xb, lb in CROSS_JOINTS]

# Portcullis lintel: a straight stone beam across the open front, iron grille half raised.
LINTEL_Y = (-87.0, -79.0)
LINTEL_Z = (38.0, S.CELLAR_H)
LINTEL_HALF = 92.0
LINTEL_JOINTS = (-71.0, -44.0, -19.0, 8.0, 33.0, 61.0)
BARS_X = [-70.0 + 14.0 * i for i in range(11)]   # forged iron: the one regular thing in the dungeon
BAR_W, BAR_BOTTOM = 2.4, 32.0


def _at(r, deg, z=0.0):
    a = math.radians(deg)
    return bd.Location((r * math.cos(a), r * math.sin(a), z))


def _open_gap(h, z0=0.0):
    pts = [(0, 0)] + [(300 * math.cos(math.radians(S.OPEN_DIR_DEG + t)), 300 * math.sin(math.radians(S.OPEN_DIR_DEG + t)))
                      for t in (-S.OPEN_DEG / 2, 0, S.OPEN_DEG / 2)]
    return bd.extrude(bd.make_face(bd.Polyline(*pts, close=True)), h).moved(bd.Location((0, 0, z0)))


# ---- 1. drum -------------------------------------------------------------------------------
def drum():
    slab = bd.Cylinder(W.R_OUT, FLOOR_TOP, align=Z)
    ring = bd.Cylinder(W.R_OUT, S.CELLAR_H, align=Z) - bd.Cylinder(W.R_IN, S.CELLAR_H, align=Z) - _open_gap(S.CELLAR_H + 1, -0.5)
    d = slab + ring
    return bd.chamfer(d.edges().filter_by(bd.GeomType.CIRCLE).group_by(bd.Axis.Z)[0].filter_by(lambda e: e.radius > 100), 0.4)


# ---- 2. newel and spindle socket -------------------------------------------------------------
def newel():
    f_bot = NEWEL_TOP - H.BOSS[1] - H.FLANGE[1]
    rf = H.FLANGE[0] / 2
    cone_bot = f_bot - (rf - NEWEL_R)
    step_top = PLINTH[1] + FLOOR_TOP + (PLINTH[0] - NEWEL_R)
    pts = [(0, 0), (PLINTH[0], 0), (PLINTH[0], FLOOR_TOP + PLINTH[1]), (NEWEL_R, step_top), (NEWEL_R, cone_bot),
           (rf, f_bot), (rf, NEWEL_TOP - H.BOSS[1]), (H.BOSS[0] / 2, NEWEL_TOP - H.BOSS[1]), (H.BOSS[0] / 2, NEWEL_TOP),
           (0, NEWEL_TOP)]
    return bd.revolve(bd.make_face(bd.Polyline(*[(r, 0, z) for r, z in pts], close=True)), bd.Axis.Z, 360)


def newel_cuts():
    cuts = [bd.Cylinder(SPINDLE_HOLE / 2, NEWEL_TOP - SPINDLE_BOTTOM + 1, align=Z).moved(bd.Location((0, 0, SPINDLE_BOTTOM)))]
    # floor 1's click partner: same pocket, same radius as a collar's, opening from the top
    cuts.append(bd.Cylinder(H.MAG_POCKET[0] / 2, H.MAG_POCKET[1], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
        bd.Location((S.CLICK_R, 0, NEWEL_TOP - H.BOSS[1]))))
    grub = bd.Cylinder(2.0, NEWEL_R + 3, align=Z).rotate(bd.Axis.Y, 90).moved(bd.Location((0, 0, GRUB_Z)))
    cuts.append(grub.rotate(bd.Axis.Z, GRUB_AT))
    for z in NEWEL_COURSES:
        v = bd.make_face(bd.Polyline((NEWEL_R + 0.3, 0, z - 0.9), (NEWEL_R - 0.6, 0, z), (NEWEL_R + 0.3, 0, z + 0.9), close=True))
        cuts.append(bd.revolve(v, bd.Axis.Z, 360))
    return cuts


# ---- 3. start spaces -------------------------------------------------------------------------
def start_cuts():
    cuts = []
    for a in START_ANG:
        loc = _at(START_R, a)
        cuts.append(loc * _socket_recess().moved(bd.Location((0, 0, FLOOR_TOP - S.DISC_T))))
        cuts.append(loc * bd.Cylinder(START_MAG[0] / 2, START_MAG[1], align=Z))
    return cuts


# ---- 4. the tomb over the AAA bay ------------------------------------------------------------
def _tomb_loc():
    return _at(TOMB_R, TOMB_AT) * bd.Location((0, 0, 0), (0, 0, TOMB_AT - 90))   # long side along the wall


def tomb():
    t = bd.Box(*TOMB, align=Z)
    t = bd.chamfer(t.edges().group_by(bd.Axis.Z)[-1], 1.6)                         # worn lid edge
    seam = bd.extrude(bd.make_face(bd.Polyline((0.01, 0, -0.6), (-0.6, 0, 0), (0.01, 0, 0.6), close=True)), TOMB[0] + 2,
                      dir=(0, 1, 0)).rotate(bd.Axis.Z, -90)                         # V lid seam: no flat ceiling
    t -= seam.moved(bd.Location((-TOMB[0] / 2 - 1, -TOMB[1] / 2, TOMB[2] - 3.5)))
    t -= bd.Box(TOMB[0] - 16, TOMB[1] - 13, 0.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
        bd.Location((1.0, 0, TOMB[2])))                                              # sunk lid panel
    for (x0, y0), (x1, y1) in zip(TOMB_CRACK, TOMB_CRACK[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        t -= bd.Box(L + 0.5, 0.5, 0.5, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((-0.25, 0, 0))).rotate(
            bd.Axis.Z, math.degrees(math.atan2(y1 - y0, x1 - x0))).moved(bd.Location((x0, y0, TOMB[2] - 0.6)))
    return _tomb_loc() * t


def tomb_cuts():
    loc = _tomb_loc()
    cuts = [loc * bd.Box(*AAA_IN, align=Z)]
    cuts.append(loc * bd.Box(TOMB[0] - 0.6, TOMB[1] - 0.6, LID_T, align=Z).moved(bd.Location((0, 0, -0.01))))
    for sx in (-1, 1):
        cuts.append(loc * bd.Cylinder(2.0, 6.5, align=Z).moved(bd.Location((sx * (AAA_IN[0] / 2 + 3.5), 0, 0))))
    # wire run under the slab: tomb → the wall conduit
    a0, a1 = TOMB_AT, W.CONDUIT_AT
    p0 = _at(TOMB_R + AAA_IN[1] / 2 - 2, a0 - 12).position
    p1 = _at((W.R_IN + W.R_OUT) / 2, a1).position
    run = bd.Box((p1 - p0).length + 3, 2.4, 2.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
    cuts.append(run.rotate(bd.Axis.Z, math.degrees(math.atan2(p1.Y - p0.Y, p1.X - p0.X))).moved(bd.Location((p0.X, p0.Y, 0))))
    return cuts


def bay_lid_aaa():
    loc = _tomb_loc()
    lid = bd.Box(TOMB[0] - 1.0, TOMB[1] - 1.0, LID_T - 0.2, align=Z).moved(bd.Location((0, 0, 0.0)))
    for sx in (-1, 1):
        lid -= bd.Cylinder(1.7, LID_T, align=Z).moved(bd.Location((sx * (AAA_IN[0] / 2 + 3.5), 0, 0)))
    lid -= bd.Box(12, 7, LID_T, align=Z)                                             # reach the switch
    lid = loc * lid
    lid.label, lid.color = "AAA lid", "#5a5d63"
    return lid


# ---- 5. portcullis ---------------------------------------------------------------------------
def lintel():
    y0, y1 = LINTEL_Y
    z0, z1 = LINTEL_Z
    beam = bd.Box(2 * LINTEL_HALF, y1 - y0, z1 - z0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).moved(
        bd.Location((0, y0, z0)))
    beam = bd.chamfer(beam.edges().filter_by(bd.Axis.X).group_by(bd.Axis.Z)[0].sort_by(bd.Axis.Y)[0], 1.5)  # worn lower front edge
    beam &= bd.Cylinder(W.R_OUT, S.CELLAR_H + 1, align=Z)
    for x in LINTEL_JOINTS:                                                           # voussoir joints, front face
        beam -= bd.Box(W.JOINT_W, 1.2, z1 - z0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).moved(
            bd.Location((x, y0 - 0.6, z0)))
    grille = []
    by = (y1 - BAR_W, y1)                                                             # flush with the back: prints on its back
    for x in BARS_X:
        grille.append(bd.Box(BAR_W, BAR_W, z0 - BAR_BOTTOM, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).moved(
            bd.Location((x, by[0], BAR_BOTTOM))))
        tip = bd.extrude(bd.make_face(bd.Polyline((x - BAR_W / 2, 0, BAR_BOTTOM), (x + BAR_W / 2, 0, BAR_BOTTOM),
                                                  (x, 0, BAR_BOTTOM - 2.0), close=True)), BAR_W, dir=(0, 1, 0))
        grille.append(tip.moved(bd.Location((0, by[0], 0))))
    grille.append(bd.Box(BARS_X[-1] - BARS_X[0] + BAR_W, 2.0, 2.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).moved(
        bd.Location((0, y1 - 2.0, 34.5))))
    p = beam + bd.Compound(children=grille)
    p.label, p.color = "portcullis", IRON
    return p


def lintel_slot():
    y0, y1 = LINTEL_Y
    return bd.Box(2 * LINTEL_HALF + 0.4, y1 - y0 + 0.4, LINTEL_Z[1] - LINTEL_Z[0] + 1, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).moved(
        bd.Location((0, y0 - 0.2, LINTEL_Z[0] - 0.2)))


# ---- 6. stone ------------------------------------------------------------------------------
def _course_z():
    z, out = 0.0, []
    for h in COURSES:
        out.append((z, h))
        z += h
    return out


def ring_joints():
    cuts = []
    for z0, _ in _course_z()[1:]:
        for r, inward in ((W.R_OUT, -1), (W.R_IN, 1)):
            tip, lip = r + inward * W.JOINT_D, r - inward * 0.3
            v = bd.make_face(bd.Polyline((lip, 0, z0 - W.JOINT_D - 0.3), (tip, 0, z0), (lip, 0, z0 + W.JOINT_D + 0.3), close=True))
            cuts.append(bd.revolve(v, bd.Axis.Z, 360))
    zs, arc = _course_z(), math.radians(W.SPAN) * W.R_OUT
    for face_r, order in ((W.R_OUT, range(len(COURSES))), (W.R_IN, INNER_ORDER)):
        scale = face_r / W.R_OUT
        for c, src in enumerate(order):
            z0, h = zs[c]
            s = 0.0
            for length in STONES[src]:
                s += length * scale
                if s < arc * scale - 4:
                    cuts.append(W._vertical_joint(face_r, W.START + math.degrees(s / face_r), z0 + 0.25, h - 0.5))  # ends inside the V: no zero-length edges
    for c, i, corner in CHIPS:
        z0, h = zs[c]
        s = sum(STONES[c][:i]) + (STONES[c][i] if corner[1] == "r" else 0)
        z = z0 + (h if corner[0] == "t" else 0)
        nub = bd.Box(1.6, 4.8, 4.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).rotate(bd.Axis.X, 45)
        cuts.append(nub.moved(bd.Location((W.R_OUT, 0, z))).rotate(bd.Axis.Z, W.START + math.degrees(s / W.R_OUT)))
    return cuts


def floor_joints():
    cuts = []
    for (x0, y0), (x1, y1) in FLOOR_JOINTS:
        L = math.hypot(x1 - x0, y1 - y0)
        g = bd.Box(L, 0.9, 0.6, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MAX))
        cuts.append(g.rotate(bd.Axis.Z, math.degrees(math.atan2(y1 - y0, x1 - x0))).moved(bd.Location((x0, y0, FLOOR_TOP))))
    keep = bd.Cylinder(W.R_IN - 0.5, FLOOR_TOP + 1, align=Z) - bd.Cylinder(PLINTH[0] + 1, FLOOR_TOP + 1, align=Z)
    return [c & keep for c in cuts]


FLAG_CHIPS = [(1, 0.0), (2, 1.0), (4, 0.0), (6, 1.0), (8, 0.0), (10, 1.0), (12, 0.0)]   # (cross joint, which end)
CHIP_DEPTH = 0.7


def floor_chips():
    """Chipped flagstone corners where a cross joint meets its neighbour: a V notch 0.7 mm deep, as if
    a dropped iron had knocked the edge off. Printable: the notch opens upward."""
    cuts = []
    half_diag = 3.0 * math.sqrt(2) / 2
    for i, end in FLAG_CHIPS:
        xa, la, xb, lb = CROSS_JOINTS[i]
        x, y = _on(la, xa) if end == 0.0 else _on(lb, xb)
        if abs(y) > 100:                                   # front/back edge: chip on the inside instead
            y = y * 0.9
        n = bd.Box(3.0, 3.0, 3.0).rotate(bd.Axis.X, 45).rotate(bd.Axis.Z, 25 + 40 * i)
        cuts.append(n.moved(bd.Location((x, y, FLOOR_TOP + half_diag - CHIP_DEPTH))))
    keep = bd.Cylinder(W.R_IN - 0.5, FLOOR_TOP + 3, align=Z) - bd.Cylinder(PLINTH[0] + 1, FLOOR_TOP + 3, align=Z)
    return [c & keep for c in cuts]


def fixings():
    cuts = []
    for a in W.DOWELS:
        cuts.append(bd.Cylinder(2.15, 6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
            _at((W.R_IN + W.R_OUT) / 2, a, S.CELLAR_H)))
    cuts.append(bd.Cylinder(1.6, S.CELLAR_H, align=Z).moved(_at((W.R_IN + W.R_OUT) / 2, W.CONDUIT_AT)))
    cuts += W.taps(0)                                 # the torch strap's wires (Task 7)
    from stair import cellar_floor_pin_holes          # the Dungeon's own flight is pinned here (Task 5)
    cuts += cellar_floor_pin_holes()
    return cuts


# ---- the cellar ------------------------------------------------------------------------------
def cellar_base(stage: int = 6) -> bd.Part:
    b = drum()
    if stage >= 2:
        b += newel()
    if stage >= 4:
        b += tomb()
    cuts = []
    if stage >= 6:
        cuts += floor_joints() + ring_joints() + floor_chips()
    if stage >= 2:
        cuts += newel_cuts()
    if stage >= 3:
        cuts += start_cuts()
    if stage >= 4:
        cuts += tomb_cuts()
    if stage >= 5:
        cuts += [lintel_slot()]
    if stage >= 6:
        cuts += fixings()
    if cuts:
        b -= bd.Compound(children=cuts)
    b.label, b.color = "cellar", CHARCOAL
    return b


@model
def cellar_00_plan():
    """Plan sketch: what goes where before any solid."""
    def ring(r, w=0.8):
        return bd.Circle(r + w / 2) - bd.Circle(r - w / 2)

    def box(w, h, loc, pen=0.8):
        return (bd.Rectangle(w + pen, h + pen) - bd.Rectangle(w - pen, h - pen)).moved(loc)

    f = ring(W.R_OUT) + ring(W.R_IN) + ring(PLINTH[0]) + ring(NEWEL_R) + ring(64, 0.4)   # 64: floor 1's bay sweeps inside
    f -= _open_gap(1, -0.5).moved(bd.Location((0, 0, 0))) & (bd.Circle(W.R_OUT + 1) - bd.Circle(W.R_IN - 1))
    for a in START_ANG:
        f += ring(S.SOCKET_D / 2).moved(_at(START_R, a))
    f += box(TOMB[0], TOMB[1], _tomb_loc())
    f += box(2 * LINTEL_HALF, LINTEL_Y[1] - LINTEL_Y[0], bd.Location((0, sum(LINTEL_Y) / 2)))
    for (x0, y0), (x1, y1) in FLOOR_JOINTS:
        L = math.hypot(x1 - x0, y1 - y0)
        f += bd.Rectangle(L, 0.4, align=(bd.Align.MIN, bd.Align.CENTER)).rotate(bd.Axis.Z, math.degrees(math.atan2(y1 - y0, x1 - x0))).moved(
            bd.Location((x0, y0)))
    f &= bd.Circle(W.R_OUT + 0.4)
    f = bd.Compound(children=[f])
    f.label, f.color = "plan", CHARCOAL
    return f


@model
def cellar_01_drum():
    return cellar_base(1)


@model
def cellar_02_newel():
    return cellar_base(2)


@model
def cellar_03_start_spaces():
    return cellar_base(3)


@model
def cellar_04_tomb_bay():
    return cellar_base(4)


@model
def cellar_05_portcullis():
    return bd.Compound(children=[cellar_base(5), lintel()])


@model
def cellar():
    from stair import cellar_stair
    return bd.Compound(children=[cellar_base(), lintel(), bay_lid_aaa(), cellar_stair()])


@model
def cellar_print():
    """The base alone, for the printer."""
    return cellar_base()


@model
def portcullis_print():
    """Printed flat on its back face."""
    p = lintel().rotate(bd.Axis.X, -90)
    return p.moved(bd.Location((0, 0, -p.bounding_box().min.Z)))


if __name__ == "__main__":
    cellar_00_plan()
    cellar_01_drum()
    cellar_02_newel()
    cellar_03_start_spaces()
    cellar_04_tomb_bay()
    cellar_05_portcullis()
    cellar()
    cellar_print()
    portcullis_print()
