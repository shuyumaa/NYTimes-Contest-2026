"""Floor 1, the Hall of Echoes (Chapter 1). Cold cyan.

On the disc (turns): the scrying pool, a stone basin with a translucent-cyan inlay lit from below,
and three rune pillars. On the wall (fixed): a pointed rune arch at the back, and a broken column
engaged on the left jamb of the open front, so the lens always has something close.

Check: cad run tests/check_rooms_12.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build123d as bd  # noqa: E402
from cad import model  # noqa: E402

from rooms import common as C  # noqa: E402
import wall as W  # noqa: E402

ROOM = "Hall of Echoes"
N = 1

# ---- scrying pool ----------------------------------------------------------------------------
POOL_AT = (88.0, 90.0)                 # over the up-hole at 90°
POOL_R = (13.0, 10.5, 11.5)            # outer, cavity, inlay ledge
POOL_H = (1.0, 4.5, 7.0)               # cavity floor, ledge, rim (above the disc top)
INLAY_T = 2.0
RIM_JOINTS = (12, 71, 128, 199, 262, 318)
RIM_MOULDING = (2.6, 0.5, 0.8)            # groove below the rim top, depth into the wall, height (a cut, nothing overhangs)
FLUTE = (0.8, 0.5, 1.7)                   # width, depth, offset from the face centre: two per outer face
RIPPLE = (1.4, -0.9)                   # a drop fell a little off-centre
RIPPLE_ARCS = [                        # (radius, from°, span°): broken rings, never a target
    (2.6, 35, 230),
    (5.4, 110, 150), (5.7, 300, 70),
    (8.3, 150, 95), (8.6, 268, 34),
]
# ---- rubble: the broken column's missing drum, rolled onto the disc, and two chips -------------
DRUM = dict(r=91.0, deg=45.0, radius=5.8, length=10.5, flat=1.3, tilt=17.0)
CHIPS = [(86.0, 72.0, 3.6, 2.6, 2.2, 23.0), (100.0, 36.0, 2.8, 2.2, 1.7, -41.0)]   # r, deg, l, w, h, turn

# ---- rune pillars: (r, deg, height, runes bottom-up), placed by eye in the free arcs ------------
PILLARS = [
    (94.0, 343.0, 62.0, ["echo", "ask", "void", "echo"]),
    (95.0, 24.0, 54.0, ["answer", "mirror", "light"]),
    (93.0, 141.0, 69.0, ["mirror", "void", "answer", "ask", "echo"]),
]
CHIPPED = {2: "capital"}

# ---- rune arch (wall, back) and broken column (wall, left jamb) --------------------------------
ARCH_AT, ARCH_SPRING = 90.0, 24.0
ARCH_CENTRE, ARCH_R_IN, ARCH_R_OUT = 44.0, 61.0, 66.0   # lancet: arcs struck from ±44, apex soffit at 46°: prints unsupported
ARCH_W, ARCH_FRAME = 2 * (ARCH_R_OUT - ARCH_CENTRE), ARCH_R_OUT - ARCH_R_IN
ARCH_RUNES = (["echo", "ask", "answer"], ["mirror", "void", "light"])
COLUMN = dict(r=114.0, offset=2.5, radius=6.0, z0=C.TOP + 1.5, top=58.0)
FLUTES = (35.0, 70.0, 105.0, 140.0, 175.0)     # degrees round the column ...
FLUTE_TURN = 18.7                              # ... turned to face the lens and the room, away from the wall


def _pool_xy(r=None, a=None):
    return C.polar(POOL_AT[0] if r is None else r, POOL_AT[1] if a is None else a)


def pool_basin():
    ro, rc, rl = POOL_R
    hf, hl, hr = POOL_H
    pts = [(0, 0), (ro, 0), (ro, hr - 0.8), (ro - 0.8, hr), (rl, hr), (rl, hl), (rc, hl), (rc, hf), (0, hf)]
    b = bd.revolve(bd.make_face(bd.Polyline(*[(r, 0, z) for r, z in pts], close=True)), bd.Axis.Z, 360)
    g = bd.Cylinder(ro + 1, RIM_MOULDING[2], align=C.Z) - bd.Cylinder(ro - RIM_MOULDING[1], RIM_MOULDING[2], align=C.Z)
    b -= g.moved(bd.Location((0, 0, hr - RIM_MOULDING[0])))
    for a in RIM_JOINTS:
        j = bd.Box(ro - rl + 1.5, 0.8, 0.5, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((rl - 0.5, 0, hr)))
        b -= j.rotate(bd.Axis.Z, a)
    x, y = _pool_xy()
    b = b.moved(bd.Location((x, y, C.TOP)))
    hx, hy = C.up_hole(90.0)
    b -= C.wire_down(hx, hy, C.TOP + hf + 0.5)
    b.label, b.color = "scrying pool", C.STONE
    return b


def pool_inlay():
    r = POOL_R[2] - 0.15
    d = bd.Cylinder(r, INLAY_T, align=C.Z)
    ox, oy = RIPPLE
    for rr, a0, span in RIPPLE_ARCS:
        arc = C.band(rr - 0.25, rr + 0.25, a0, a0 + span, 0, 0.3)
        d -= arc.moved(bd.Location((ox, oy, INLAY_T - 0.3)))
    x, y = _pool_xy()
    d = d.moved(bd.Location((x, y, C.TOP + POOL_H[1])))
    d.label, d.color = "pool inlay", C.CYAN
    return d


def _flutes(h):
    """Two carved grooves on each face that does not carry runes (−x, ±y), stopping short of base and capital."""
    w, d, off = FLUTE
    z0, z1 = 6.0, h - 6.0
    cuts = []
    for ang in (90, 180, 270):
        for o in (-off, off):
            g = bd.Box(d * 2, w, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            g = g.moved(bd.Location((4.2, o, z0))).rotate(bd.Axis.Z, ang)
            cuts.append(g)
    return cuts


def pillar(r, deg, h, word, chipped=None, flutes=True):
    p = bd.chamfer(bd.Box(11, 11, 3, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 1.0)
    shaft = bd.Box(8.4, 8.4, h - 6, align=C.Z)
    shaft = bd.chamfer(shaft.edges().filter_by(bd.Axis.Z), 1.2)
    p += shaft.moved(bd.Location((0, 0, 3)))
    cap = bd.Box(10.4, 10.4, 3, align=C.Z)
    cap = bd.chamfer(cap.edges().group_by(bd.Axis.Z)[0], 0.99)          # 45° under the capital
    cap = bd.chamfer(cap.edges().group_by(bd.Axis.Z)[-1], 0.6)
    p += cap.moved(bd.Location((0, 0, h - 3)))
    face = bd.Plane(origin=(4.2, 0, 8.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))   # the face looking at the axis
    p -= bd.Compound(children=C.rune_cuts(word, face))
    if flutes:
        p -= bd.Compound(children=_flutes(h))
    if chipped == "capital":
        p -= bd.Box(4, 4, 4).rotate(bd.Axis.X, 35).rotate(bd.Axis.Y, 20).moved(bd.Location((5.2, 5.2, h - 0.5)))
    p = C.at(r, deg, C.TOP, face="in") * p
    p.label, p.color = "rune pillar", C.STONE
    return p


def pillars():
    return [pillar(r, a, h, w, CHIPPED.get(i)) for i, (r, a, h, w) in enumerate(PILLARS)]


def _pointed(R, spring):
    """A pointed arch whose two arcs (radius R) are struck from ±ARCH_CENTRE on the springing line."""
    w = 2 * (R - ARCH_CENTRE)
    rect = bd.Rectangle(w, spring, align=(bd.Align.CENTER, bd.Align.MIN))
    a = bd.Circle(R).moved(bd.Location((-ARCH_CENTRE, spring)))
    b = bd.Circle(R).moved(bd.Location((ARCH_CENTRE, spring)))
    top = a & b & bd.Rectangle(w, R, align=(bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((0, spring)))
    return rect + top


def rune_arch():
    z0 = C.TOP + 1.5
    outer, inner = _pointed(ARCH_R_OUT, ARCH_SPRING), _pointed(ARCH_R_IN, ARCH_SPRING)
    inner = inner + bd.Rectangle(ARCH_W - 2 * ARCH_FRAME, 4, align=(bd.Align.CENTER, bd.Align.MAX))
    frame = (outer - inner)
    solid = bd.extrude(frame, 16).rotate(bd.Axis.X, 90).rotate(bd.Axis.Z, 90)     # face in the YZ plane, extruded along +X
    solid = solid.moved(bd.Location((100, 0, z0)))
    apex_in = ARCH_SPRING + math.sqrt(ARCH_R_IN ** 2 - ARCH_CENTRE ** 2)
    solid &= C.band(108.0, W.R_IN, -30, 30, 0, 100)
    for side in (-1, 1):                       # the keystone, marked by its two joints (flush: nothing hangs under it)
        j = bd.Box(1.2, 0.8, 7.5).rotate(bd.Axis.X, side * 14).moved(bd.Location((108.0, side * 2.6, z0 + apex_in + 3.4)))
        solid -= j
    for side, word in zip((-1, 1), ARCH_RUNES):
        y = side * (ARCH_W / 2 - ARCH_FRAME / 2)
        face = bd.Plane(origin=(108.0, y, z0 + 3), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
        solid -= bd.Compound(children=C.rune_cuts(word, face, scale=0.65, pitch=7.0))   # all below the springing
    solid = solid.rotate(bd.Axis.Z, ARCH_AT)
    solid.label, solid.color = "rune arch", C.STONE
    return solid


def broken_column():
    c = COLUMN
    jamb = C.S.OPEN_DIR_DEG - C.S.OPEN_DEG / 2      # 225°: the left jamb as the lens sees it
    a = jamb + math.degrees(c["offset"] / c["r"])
    x, y = C.polar(c["r"], a)
    h = c["top"] - c["z0"]
    col = bd.Cylinder(c["radius"], h, align=C.Z)
    col += bd.chamfer(bd.Cylinder(c["radius"] + 1.2, 3, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 1.0)   # base ring
    for f in FLUTES:
        col -= bd.Box(1.2, 1.0, h - 16, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Location((c["radius"], 0, 4))).rotate(bd.Axis.Z, f)
    # the break: one tilted plane and a bite out of it, cut by hand
    col -= bd.Box(30, 30, 30, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).rotate(bd.Axis.X, 19).moved(bd.Location((0, 0, h - 7)))
    col -= bd.Box(6, 8, 8).rotate(bd.Axis.Y, 40).moved(bd.Location((-3.5, 2.0, h - 6.5)))
    col = col.rotate(bd.Axis.Z, a + FLUTE_TURN).moved(bd.Location((x, y, c["z0"])))
    col -= C.band(W.R_IN, W.R_OUT + 5, jamb - 40, jamb, -10, 120)                 # meets the wall's end face
    col &= bd.Cylinder(W.R_OUT, 300, align=C.Z).moved(bd.Location((0, 0, -100)))
    col -= bd.Cylinder(C.WALL_PROP_R[0], 300, align=C.Z).moved(bd.Location((0, 0, -100)))
    col.label, col.color = "broken column", C.STONE
    return col


def drum():
    """The column's lost drum, lying where it rolled: flat-bottomed so it prints on its side."""
    c = DRUM
    L, R = c["length"], c["radius"]
    d = bd.Cylinder(R, L, align=C.Z)
    for f in FLUTES:
        d -= bd.Box(1.2, 1.0, L + 1, align=C.Z).moved(bd.Location((R, 0, -0.5))).rotate(bd.Axis.Z, f + 9)
    d -= bd.Box(20, 20, 20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).rotate(bd.Axis.X, c["tilt"]).moved(bd.Location((0, 0, L - 2.2)))
    d -= bd.Box(4, 5, 4).rotate(bd.Axis.Z, 30).moved(bd.Location((R - 0.4, -1.5, 1.0)))     # knocked rim
    d = d.rotate(bd.Axis.Y, 90).moved(bd.Location((-L / 2, 0, R - c["flat"])))               # on its side
    d &= bd.Box(40, 40, 40, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))         # the flat it rests on
    d = C.at(c["r"], c["deg"], C.TOP, face="in") * d.rotate(bd.Axis.Z, 90)                 # axis along the arc
    d.label, d.color = "fallen drum", C.STONE
    return d


def chips():
    out = []
    for r, a, l, w, h, turn in CHIPS:
        b = bd.Box(l, w, h, align=C.Z)
        b = bd.chamfer(b.edges().group_by(bd.Axis.Z)[-1], min(w, h) * 0.3)
        b = C.at(r, a, C.TOP) * b.rotate(bd.Axis.Z, turn)
        b.label, b.color = "rubble", C.STONE
        out.append(b)
    return out


def disc_props():
    return [pool_basin(), pool_inlay()] + pillars() + [drum()] + chips()


def wall_props():
    return [rune_arch(), broken_column()]


hx, hy = C.up_hole(90.0)
LED_PATHS = [[(hx, hy - 3.0, C.TOP + POOL_H[0] + 1.5), (hx, hy, C.TOP + POOL_H[0] + 1.5), (hx, hy, 0.0)]]
LED_COUNT = 1


@model
def hall_01_pool_basin():
    return pool_basin()


@model
def hall_02_pool_inlay():
    return bd.Compound(children=[pool_basin(), pool_inlay()])


@model
def hall_03_pillars():
    return bd.Compound(children=pillars())


@model
def hall_04_rune_arch():
    return rune_arch()


@model
def hall_05_broken_column():
    return broken_column()


@model
def hall_06_rubble():
    return bd.Compound(children=[drum()] + chips())


@model
def floor1():
    return C.floor_model(N, disc_props(), wall_props())


if __name__ == "__main__":
    hall_01_pool_basin()
    hall_02_pool_inlay()
    hall_03_pillars()
    hall_04_rune_arch()
    hall_05_broken_column()
    hall_06_rubble()
    floor1()
