"""Floor 2, the Scriptorium (Chapter 2). Warm candle flicker.

On the disc (turns): a lectern with an open book and two candles, a three-branch candelabrum, a book
chest with a chained book, a fallen stack of books. Five flicker LEDs, each wired down to the disc.
On the wall (fixed): two shelf runs of books at the back, a chain bar, a library ladder hooked on a
rail; a short balustrade on the right jamb of the open front.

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

ROOM = "Scriptorium"
N = 2
CUP = (2.6, 4.0, 1.6, 3.0)       # cup radius, height, LED pocket radius, pocket depth
WIRE = 1.4

# ---- disc props: (r, deg) placed by eye ---------------------------------------------------------
CANDELABRUM_AT = (C.CHANNEL_R, 60.0)
LECTERN_AT = (C.CHANNEL_R, 120.0)
CHEST_AT = (92.0, 90.0)
STACK_AT = (94.0, 168.0)
STACK = [(14.0, 10.0, 2.6, 0.0), (12.0, 9.0, 2.2, 11.0), (13.0, 9.5, 3.0, -7.0), (10.0, 7.5, 2.0, 23.0)]   # w, d, t, turn

# ---- wall props ----------------------------------------------------------------------------------
R_BACK, R_SHELF, R_BOOK = W.R_IN, 106.8, 107.6
RUNS = {
    "A": dict(a=(52.0, 96.0), shelves=(7.5, 27.5, 48.0, 67.5, 80.0), start=(0, 5, 11, 3), gaps={1: (6,), 3: (12, 13)}),
    "B": dict(a=(104.0, 150.0), shelves=(7.5, 25.5, 46.0, 66.0, 80.0), start=(8, 14, 2, 9), gaps={0: (9,), 2: (4,)}),
}
BOOK_W = [3.2, 2.4, 4.1, 2.8, 3.6, 2.2, 4.6, 3.0, 2.6, 3.9, 2.4, 3.3, 4.4, 2.7, 3.1, 2.3, 3.8, 2.9]
BOOK_DROP = [0.0, 2.5, 1.0, 4.0, 0.5, 3.0, 0.0, 1.5, 5.0, 2.0, 0.5, 3.5, 1.0, 0.0, 2.5, 4.5, 1.5, 0.0]
BOOK_GAP = 0.8                    # every spine stands clear of the next
CHAIN_BARS = {"A": 2, "B": 1}     # which shelf carries the chain bar
LADDER = dict(run="A", at=58.0, width=14.0, rungs=9.0, rail_z=74.0)
RAIL_JAMB = C.S.OPEN_DIR_DEG + C.S.OPEN_DEG / 2      # 315°: right jamb as the lens sees it
RAILING = dict(span=16.0, r=(108.6, 111.4), h=22.0, baluster_pitch=3.2)


def _w(loc, p):
    v = (loc * bd.Location(p)).position
    return (v.X, v.Y, v.Z)


def _chan(p0, p1, d=WIRE):
    """A straight wire channel between two points."""
    a, b = bd.Vector(*p0), bd.Vector(*p1)
    L = (b - a).length
    c = bd.Cylinder(d / 2, L + 0.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((0, 0, -0.3)))
    return c.moved(bd.Location(bd.Plane(origin=a, z_dir=(b - a).normalized()).location))


def _cup(x, y, z):
    r, h, pr, pd = CUP
    c = bd.Cylinder(r, h, align=C.Z).moved(bd.Location((x, y, z)))
    c = bd.chamfer(c.edges().group_by(bd.Axis.Z)[-1], 0.5)
    c = bd.chamfer(c.edges().group_by(bd.Axis.Z)[0], 1.0)          # 45° underside: no overhang where it sits on an arm
    return c, bd.Cylinder(pr, pd + 0.01, align=C.Z).moved(bd.Location((x, y, z + h - pd)))


# ---- candelabrum ------------------------------------------------------------------------------
# Wax that ran over each cup's lip: (cup index, angle°, length mm). Uneven on purpose: candles burn unevenly.
DRIPS = [(0, 20, 2.4), (0, 145, 1.4), (0, 250, 2.0), (1, 60, 1.8), (1, 200, 2.5), (1, 310, 1.1),
         (2, 95, 2.2), (2, 170, 1.3), (2, 330, 2.6)]
DRIP_R = 0.5                                   # Ø1.0 bead: above the 0.8 feature floor
CUPS = [(0.0, 0.0, 30.0), (0.0, -9.0, 31.5), (0.0, 9.0, 31.5)]


def _drips_local():
    r, h = CUP[0], CUP[1]
    out = []
    for i, ang, L in DRIPS:
        x, y, z = CUPS[i]
        top = z + h - 0.05
        rr = r - DRIP_R + 0.15                  # sunk 0.15 into the cup wall so it fuses
        d = bd.Cylinder(DRIP_R, L, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((rr, 0, top)))
        d += bd.Cone(DRIP_R, 0.05, 0.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((rr, 0, top - L)))  # the bead tapers: 40° underside
        d += bd.Sphere(DRIP_R * 1.15).moved(bd.Location((rr, 0, top - L + 0.2)))
        out.append(d.rotate(bd.Axis.Z, ang).moved(bd.Location((x, y, 0))))
    return out


def wax_drips():
    loc = C.at(*CANDELABRUM_AT, C.TOP, face="in")
    return [loc * d for d in _drips_local()]


def _candelabrum_local():
    body = bd.chamfer(bd.Cylinder(6, 2, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 0.8)
    body += bd.Cylinder(1.8, 30, align=C.Z).moved(bd.Location((0, 0, 1.5)))
    body += bd.Cylinder(2.6, 1.2, align=C.Z).moved(bd.Location((0, 0, 14)))        # a knop halfway up
    pockets, paths = [], []
    cups = CUPS
    for x, y, z in cups[1:]:
        L = math.hypot(y, 9.0)
        arm = bd.Box(3.2, 3.2, L + 2, align=C.Z).rotate(bd.Axis.X, math.degrees(math.atan2(-y, 9.0)))
        body += arm.moved(bd.Location((0, 0, 22.0)))
    for x, y, z in cups:
        c, pk = _cup(x, y, z)
        body += c
        pockets.append(pk)
    body = body.fuse(*_drips_local())
    for x, y, z in cups:
        top = (x, y, z + CUP[1] - CUP[3])
        paths.append([(x, y, z + CUP[1] - 1.0), top] + ([(0.0, 0.0, 22.0)] if y else []) + [(0.0, 0.0, -C.TOP)])
    chans = [_chan((0, 0, -1), (0, 0, 31))] + [_chan((0, y, z + CUP[1] - CUP[3]), (0, 0, 22.0)) for x, y, z in cups[1:]]
    body -= bd.Compound(children=pockets + chans)
    return body, paths


def candelabrum():
    loc = C.at(*CANDELABRUM_AT, C.TOP, face="in")
    b, _ = _candelabrum_local()
    b = loc * b
    b.label, b.color = "candelabrum", C.IRON
    return b


# ---- lectern ----------------------------------------------------------------------------------
DESK = (14.0, 18.0, 27.0, 29.0, 34.0)       # depth (radial), width, underside z, low edge z, high edge z


def _desk_z(x):
    d, w, zu, zl, zh = DESK
    return zl + (d / 2 - x) / d * (zh - zl)


def _lectern_local():
    d, w, zu, zl, zh = DESK
    body = bd.chamfer(bd.Box(12, 12, 3, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 1.0)
    body += bd.chamfer(bd.Box(5, 5, zu - 3 - 7.5 + 0.01, align=C.Z).edges().filter_by(bd.Axis.Z), 0.8).moved(bd.Location((0, 0, 3)))
    corbel = bd.loft([bd.Plane.XY.offset(zu - 7.5) * bd.Rectangle(5, 5), bd.Plane.XY.offset(zu) * bd.Rectangle(d, w)])   # 41° flanks
    body += corbel
    prof = bd.make_face(bd.Polyline((d / 2, 0, zu), (d / 2, 0, zl), (-d / 2, 0, zh), (-d / 2, 0, zu), close=True))
    body += bd.extrude(prof, w / 2, both=True, dir=(0, 1, 0))
    # the open book, lying on the slope
    slope = math.atan2(zh - zl, d)
    plane = bd.Plane(origin=(0, 0, _desk_z(0)), x_dir=(-math.cos(slope), 0, math.sin(slope)), z_dir=(math.sin(slope), 0, math.cos(slope)))
    book = bd.Box(11, 8, 1.6, align=C.Z)
    book -= bd.Box(0.8, 9, 0.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0, 0, 1.6)))   # gutter
    for yy in (-3.1, -2.4, 2.4, 3.1):                                                                                # page edges
        book -= bd.Box(12, 0.3, 0.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0, yy * 1.3, 1.6 - 0.5)))
    body += plane.location * book.moved(bd.Location((1.0, 0, 0)))
    pockets, paths, chans = [], [], [_chan((0, 0, -1), (0, 0, zu - 7.5))]
    for sy in (-1, 1):
        x, y = -4.5, sy * 6.8
        z = _desk_z(x) - 0.5
        c, pk = _cup(x, y, z)
        body += c
        pockets.append(pk)
        bottom = (x, y, z + CUP[1] - CUP[3])
        chans.append(_chan(bottom, (0, 0, zu - 7.5)))
        paths.append([(x, y, z + CUP[1] - 1.0), bottom, (0.0, 0.0, zu - 7.5), (0.0, 0.0, -C.TOP)])
    body -= bd.Compound(children=pockets + chans)
    return body, paths


def lectern():
    loc = C.at(*LECTERN_AT, C.TOP, face="in")
    b, _ = _lectern_local()
    b = loc * b
    b.label, b.color = "lectern", C.WOOD
    return b


# ---- chest and the fallen stack ------------------------------------------------------------------
def chest():
    w, d, h = 18.0, 11.0, 7.0
    c = bd.Box(d, w, h, align=C.Z)
    lid = bd.Cylinder(d / 2, w, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).rotate(bd.Axis.X, 90).moved(bd.Location((0, 0, h)))
    c += lid & bd.Box(d, w, d / 2 + 0.01, align=C.Z).moved(bd.Location((0, 0, h)))
    for y in (-5.5, 5.5):                                                        # iron straps, 0.4 proud
        strap = bd.Box(d + 0.8, 1.6, h, align=C.Z) + (bd.Cylinder(d / 2 + 0.4, 1.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).rotate(
            bd.Axis.X, 90).moved(bd.Location((0, 0, h))) & bd.Box(d + 1, 2, d / 2 + 1, align=C.Z).moved(bd.Location((0, 0, h))))
        c += strap.moved(bd.Location((0, y, 0)))
    c += bd.Box(0.6, 3.0, 3.6, align=C.Z).moved(bd.Location((d / 2 + 0.3, 0, h - 4.2)))      # hasp, facing the axis
    book = bd.Box(7, 9, 2, align=C.Z).rotate(bd.Axis.Z, 8).moved(bd.Location((0.5, -1.0, h + d / 2 - 0.4)))
    c += book
    for i, z in enumerate((h - 1.4, h - 3.6, h - 5.8)):                          # the book's chain, link by link down the front
        if i % 2 == 0:
            link = bd.Box(0.6, 2.4, 2.2, align=C.Z) - bd.Box(1, 1.0, 1.0, align=C.Z).moved(bd.Location((0, 0, 0.6)))
        else:
            link = bd.Box(0.6, 0.8, 2.2, align=C.Z)
        c += link.moved(bd.Location((d / 2 + 0.3, 3.0, z)))
    c = C.at(*CHEST_AT, C.TOP, face="in") * c
    c.label, c.color = "book chest", C.WOOD
    return c


def book_stack():
    s, z = None, 0.0
    for w, d, t, turn in STACK:
        b = bd.chamfer(bd.Box(d, w, t, align=C.Z).edges().filter_by(bd.Axis.Y), 0.3).rotate(bd.Axis.Z, turn).moved(bd.Location((0, 0, z)))
        s = b if s is None else s + b
        z += t
    s = C.at(*STACK_AT, C.TOP, face="in") * s
    s.label, s.color = "fallen books", C.PARCHMENT
    return s


# ---- shelves (wall) ---------------------------------------------------------------------------
def _deg(mm, r=110.0):
    return math.degrees(mm / r)


BAND = (0.5, 0.6)                    # spine-band groove depth, height: each band reads as a raised cord between two grooves


def _spine_bands(a, w, z0, z1, j):
    """Grooves across one spine. Tall folios get three cords, small books two; positions vary with the book."""
    n = 3 if z1 - z0 > 16 else 2
    cuts = []
    for k in range(n):
        f = (k + 1) / (n + 1) + (0.04 if j % 2 else -0.03)
        zc = z0 + f * (z1 - z0)
        for dz in (-0.55, 0.55):
            cuts.append(C.band(R_BOOK - 0.2, R_BOOK + BAND[0], a - 0.05, a + _deg(w) + 0.05, zc + dz - BAND[1] / 2, zc + dz + BAND[1] / 2))
    return cuts


def shelf_run(key, bands=True):
    run = RUNS[key]
    a0, a1 = run["a"]
    zs = [C.TOP + z for z in run["shelves"]]
    post = _deg(2.0)
    body = C.band(R_SHELF - 0.4, R_BACK, a0, a0 + post, C.TOP + 1.0, zs[-1] + 2) + C.band(R_SHELF - 0.4, R_BACK, a1 - post, a1, C.TOP + 1.0, zs[-1] + 2)
    for z in zs[:-1]:
        body += C.band(R_SHELF, R_BACK, a0, a1, z, z + 2)
    body += C.band(R_SHELF - 0.8, R_BACK, a0 - 0.6, a1 + 0.6, zs[-1], zs[-1] + 2.4)          # cornice
    books = []
    for i, (z_lo, z_hi) in enumerate(zip(zs[:-1], zs[1:])):
        gap_h = z_hi - (z_lo + 2) - 0.6
        a, j, slot = a0 + post + _deg(BOOK_GAP), run["start"][i], 0
        while True:
            w = BOOK_W[j % len(BOOK_W)]
            if a + _deg(w) > a1 - post - _deg(BOOK_GAP):
                break
            if slot not in run["gaps"].get(i, ()):
                zt = z_lo + 2 + gap_h - BOOK_DROP[j % len(BOOK_DROP)]
                bk = C.band(R_BOOK, R_BACK, a, a + _deg(w), z_lo + 2, zt)
                if bands:
                    bk -= bd.Compound(children=_spine_bands(a, w, z_lo + 2, zt, j))
                books.append(bk)
            a += _deg(w + BOOK_GAP)
            j, slot = j + 1, slot + 1
    body = body.fuse(*books)
    k = CHAIN_BARS.get(key)
    if k is not None:
        zb = zs[k] + 2 + 7.0
        body += C.band(R_BOOK - 0.6, R_BOOK, a0, a1, zb, zb + 1.2)
    if LADDER["run"] == key:
        body += ladder(zs)
    body.label, body.color = f"shelves {key}", C.WOOD
    return body


def ladder(zs):
    L = LADDER
    rz = C.TOP + L["rail_z"]
    rail = C.band(105.6, R_SHELF, RUNS[L["run"]]["a"][0], RUNS[L["run"]]["a"][1], rz, rz + 1.2)
    a, b = L["at"], L["at"] + _deg(L["width"])
    side = _deg(1.6)
    lad = C.band(105.2, R_SHELF, a, a + side, C.TOP + 1.5, rz + 1.2) + C.band(105.2, R_SHELF, b - side, b, C.TOP + 1.5, rz + 1.2)
    z = C.TOP + 1.5 + 6.0
    while z < rz - 4:
        lad += C.band(105.6, 106.4, a, b, z, z + 1.2)
        z += L["rungs"]
    lad += C.band(105.2, R_SHELF, a, b, rz + 1.2, rz + 2.4)             # the hook over the rail
    return rail + lad


def railing():
    R = RAILING
    r0, r1 = R["r"]
    a1, a0 = RAIL_JAMB, RAIL_JAMB - _deg(R["span"], (r0 + r1) / 2)
    z0, z1 = C.TOP + 1.5, C.TOP + 1.5 + R["h"]
    rail = C.band(r0, r1, a0, a1, z1, z1 + 2.4) + C.band(r0 + 0.3, r1 - 0.3, a0, a1, z0, z0 + 2.0)
    rail = bd.chamfer(rail.edges().filter_by(bd.GeomType.CIRCLE).filter_by(lambda e: e.center().Z > z1 + 2.3), 0.5)
    rm = (r0 + r1) / 2
    a = a0 + _deg(4.5, rm)
    while a < a1 - _deg(2.0, rm):
        x, y = C.polar(rm, a)
        bal = bd.Cylinder(0.9, R["h"] - 2.0, align=C.Z) + bd.Cylinder(1.3, 2.0, align=C.Z).moved(bd.Location((0, 0, (R["h"] - 2.0) / 2 - 1)))
        rail += bal.moved(bd.Location((x, y, z0 + 2.0)))
        a += _deg(R["baluster_pitch"], rm)
    x, y = C.polar(rm, a0 + _deg(1.6, rm))
    newel = bd.chamfer(bd.Box(3.4, 3.4, R["h"] + 5, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 1.0).rotate(bd.Axis.Z, a0)
    rail += newel.moved(bd.Location((x, y, z0)))
    rail -= bd.Cylinder(C.WALL_PROP_R[0], 300, align=C.Z).moved(bd.Location((0, 0, -100)))
    rail &= bd.Cylinder(W.R_OUT, 300, align=C.Z).moved(bd.Location((0, 0, -100)))
    rail.label, rail.color = "balustrade", C.WOOD
    return rail


def disc_props():
    return [candelabrum(), lectern(), chest(), book_stack()]


def wall_props():
    return [shelf_run("A"), shelf_run("B"), railing()]


def _led_paths():
    out = []
    for at, local in ((CANDELABRUM_AT, _candelabrum_local), (LECTERN_AT, _lectern_local)):
        loc = C.at(*at, C.TOP, face="in")
        _, paths = local()
        out += [[_w(loc, p) for p in path] for path in paths]
    return out


LED_PATHS = _led_paths()
LED_COUNT = 5


@model
def scriptorium_01_candelabrum():
    return candelabrum()


@model
def scriptorium_02_lectern():
    return lectern()


@model
def scriptorium_03_chest_and_books():
    return bd.Compound(children=[chest(), book_stack()])


@model
def scriptorium_04_shelves():
    return bd.Compound(children=[shelf_run("A"), shelf_run("B")])


@model
def scriptorium_05_railing():
    return railing()


@model
def floor2():
    return C.floor_model(N, disc_props(), wall_props())


if __name__ == "__main__":
    scriptorium_01_candelabrum()
    scriptorium_02_lectern()
    scriptorium_03_chest_and_books()
    scriptorium_04_shelves()
    scriptorium_05_railing()
    floor2()
