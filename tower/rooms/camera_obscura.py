"""Floor 3, the Camera Obscura (Chapter 3: photo and film). Amber.

On the wall (fixed): a lens port at the back-left, a stone boss with a clear-PLA lens and an amber
LED behind it, wired straight back into the wall conduit; opposite it, at the right jamb, the
projection screen, with the image the lens throws carved faintly into the linen: the tower itself,
upside down and back to front, as a real camera obscura shows it; two portrait frames at the back
with 30 × 40 recesses for printed photographs.
On the disc (turns): a map table with a lantern, and a crate of glass plates.

Check: cad run tests/check_rooms_34.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build123d as bd  # noqa: E402
from cad import model  # noqa: E402

from rooms import common as C  # noqa: E402
import wall as W  # noqa: E402

ROOM = "Camera Obscura"
N = 3
BRASS, CLEAR, AMBER = "#b08d57", "#dfeef2", "#e8a33c"

# ---- lens port (wall, back-left, on the conduit) ------------------------------------------------
LENS_AT = W.CONDUIT_AT
LENS_Z = W.TAPS[N][0] + C.SEC_Z0           # 52: the wall's tap is cut at this height
BOSS = dict(half_w=12.0, below=15.0, above=11.0, face=6.0)     # local x = depth from the wall face
RING = (7.0, 5.0)                          # brass ring, outer and inner radius
LENS = (5.0, 1.8)                          # clear disc: radius, thickness (seat is 0.1 bigger)
LENS_RING = (1.2, 8)                       # brass bezel thickness, knurl notches round its edge
RAYS = [(-13, 3.2), (197, 3.4), (223, 5.0), (252, 6.1), (281, 5.3), (309, 4.4), (337, 2.8)]   # (angle, length) cut by eye, under and beside the ring: the weathered top has no room

# ---- projection screen (wall, at the right jamb, opposite the lens) -----------------------------
SCREEN_A = (318.0, 350.0)
SCREEN_Z = (18.0, 74.0)
SCREEN_R = (107.0, 109.0)                  # frame face, linen face
RAIL = (1.6, 3.0)                          # side stiles in degrees, top/bottom rails in mm
# The image, drawn the right way up (u right, v up, mm from the panel centre), then flipped.
IMAGE = [
    [(-24, -14), (-10, -15), (4, -13.5), (24, -14.5)],                                   # ground
    [(-6, -14.5), (-6, 10), (-4, 10), (-4, 8), (-2, 8), (-2, 10), (0, 10), (0, 8),
     (2, 8), (2, 10), (4, 10), (4, -13.8)],                                               # the tower
    [(-1.5, -14.2), (-1.5, -9), (0, -7.8), (1.5, -9), (1.5, -14.2)],                      # its door
    [(0, 10), (0, 16), (5, 14.5), (0, 13)],                                               # flag
    [(14, -14), (14, -6)],                                                                # tree
    [(10, -6), (11, -1), (14, 2), (17, -0.5), (18, -6), (14, -6.5), (10, -6)],
    [(-18, 9), (-16, 10.2), (-14, 9), (-12, 10.4), (-10, 9.2)],                           # a bird
]
GROOVE = (0.8, 0.6)                        # wide enough to hold a dark wash on camera

# ---- portraits (wall, back) ---------------------------------------------------------------------
PHOTO = (30.0, 40.0)                       # recess for a printed photograph, w × h
PORTRAITS = [(72.0, 46.0, 2.5), (103.0, 51.0, -1.5)]     # (deg, z centre, hangs crooked by)
FRAME = (4.0, 5.5)                         # border width, front face (mm in from the wall face)
CREST = (0, 14.0, 4.0)                     # which portrait gets a crest: its index, width, height
FRAME_BACK = 2.0                           # its back, flat: the corners just clear the curved wall

# ---- disc props ---------------------------------------------------------------------------------
TABLE_AT = 90.0                            # the pedestal stands on the 90° up-hole
TABLE = dict(u0=-5.0, u1=20.0, depth=13.0, h=19.0, top_t=2.0, leg2=16.0)
COAST = [(1.5, -4.5), (4.0, -2.0), (5.0, 1.5), (8.5, 2.5), (10.0, 0.5), (13.5, 1.0), (15.5, 4.0)]
CRATE = dict(r=92.0, deg=38.0, size=(12.0, 9.0, 7.0), plates=(-4.0, -2.2, -0.1, 1.8, 3.9), turn=11.0)


def _local(r, deg, z=0.0):
    return C.at(r, deg, z, face="in")


# ---- lens -----------------------------------------------------------------------------------------
def lens_boss():
    b = BOSS
    blk = bd.Box(b["face"] + 2, 2 * b["half_w"], b["below"] + b["above"], align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
    blk = blk.moved(bd.Location((-2, 0, -b["below"])))
    blk = bd.chamfer(blk.edges().filter_by(bd.Axis.Y).group_by(bd.Axis.Z)[-1].sort_by(bd.Axis.X)[-1], 3.0)   # weathered top
    ring = bd.Cylinder(RING[0], 1.0, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((b["face"], 0, 0)))
    blk += ring
    for a, L in RAYS:                     # light cut into the stone round the ring
        g = bd.Box(1.0, L, 0.7, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)).moved(bd.Location((b["face"], RING[0] + 0.6, 0)))
        blk -= g.rotate(bd.Axis.X, a)
    seat = bd.Cylinder(LENS[0] + 0.1, 2.0, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((b["face"] - 1.0, 0, 0)))
    pocket = bd.Cylinder(2.0, 4.0, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((1.0, 0, 0)))
    wire = bd.Cylinder(0.8, 6.0, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((-4.0, 0, 0)))
    bezel = bd.Cylinder(RING[0] + 0.15, LENS_RING[0] + 0.4, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    bezel -= bd.Cylinder(LENS[0] + 0.1, LENS_RING[0] + 0.4, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    blk -= seat + pocket + wire + bezel.moved(bd.Location((b["face"] + 1.0 - LENS_RING[0], 0, 0)))    # seat for the brass bezel
    p = C.clip_to_wall(_local(W.R_IN, LENS_AT, LENS_Z) * blk)
    p.label, p.color = "lens port", C.STONE
    return p


def lens():
    d = bd.Cylinder(LENS[0], LENS[1], rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    d = bd.fillet(d.edges().sort_by(bd.Axis.X)[-1], 0.6)          # domed face
    d = _local(W.R_IN, LENS_AT, LENS_Z) * d.moved(bd.Location((BOSS["face"] - 0.9, 0, 0)))
    d.label, d.color = "lens", CLEAR
    return d


def lens_ring():
    """A separate brass bezel in front of the stone ring: printed flat, painted brass, glued on."""
    t, n = LENS_RING
    r = bd.Cylinder(RING[0], t, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    r -= bd.Cylinder(LENS[0] + 0.2, t, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    front = r.edges().filter_by(bd.GeomType.CIRCLE).group_by(bd.Axis.X)[-1]
    r = bd.chamfer(front.sort_by(lambda e: e.radius)[:1], 0.4)                 # bevelled inner lip
    for k in range(n):
        g = bd.Box(t + 1, 0.8, 0.8).moved(bd.Location((t / 2, 0, RING[0]))).rotate(bd.Axis.X, k * 360 / n + 11)
        r -= g
    r = r.moved(bd.Location((BOSS["face"] + 1.0 - t, 0, 0)))      # flush with where the stone ring stood: nothing more in the stair's path
    r = _local(W.R_IN, LENS_AT, LENS_Z) * r
    r.label, r.color = "lens ring", BRASS
    return r


# ---- screen ---------------------------------------------------------------------------------------
def _stroke(r, centre_deg, zc, p0, p1):
    """A groove from p0 to p1 (u, v in mm) on the cylinder r, as seen from the room."""
    (u0, v0), (u1, v1) = p0, p1
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    L = math.hypot(u1 - u0, v1 - v0)
    g = bd.Box(2 * GROOVE[1], L + GROOVE[0], GROOVE[0]).rotate(bd.Axis.X, math.degrees(math.atan2(v1 - v0, u1 - u0)))
    return _local(r, centre_deg - math.degrees(um / r), zc + vm) * g


def screen():
    a0, a1 = SCREEN_A
    z0, z1 = SCREEN_Z
    fr, lr = SCREEN_R
    sa, sz = RAIL
    frame = C.band(fr, W.R_IN + 1, a0, a1, z0, z1) - C.band(fr - 1, W.R_IN + 2, a0 + sa, a1 - sa, z0 + sz, z1 - sz)
    frame -= C.band(fr - 1, W.R_IN + 2, a0 + sa + 0.6, a1 - sa - 0.6, z1 - 0.6, z1 + 1)      # a worn top rail
    for a in (a0 + sa / 2, a1 - sa / 2):                                                   # pegged mortise corners
        for z in (z0 + sz / 2, z1 - sz / 2 - 0.3):
            frame += _local(fr, a, z) * bd.Cylinder(0.6, 0.6, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((-0.2, 0, 0)))
    for z in (z0 + sz, z1 - sz):                                                           # the joint line where rail meets stile
        for a in (a0 + sa, a1 - sa):
            frame -= _local(fr, a, z) * bd.Box(0.8, 0.5, 0.5)
    frame = C.clip_to_wall(frame)
    frame.label, frame.color = "screen frame", C.WOOD
    linen = C.clip_to_wall(C.band(lr, W.R_IN + 1, a0 + sa, a1 - sa, z0 + sz, z1 - sz))
    mid, zc = (a0 + a1) / 2, (z0 + z1) / 2
    cuts = []
    for line in IMAGE:
        pts = [(-u, -v) for u, v in line]          # upside down and back to front
        cuts += [_stroke(lr, mid, zc, p, q) for p, q in zip(pts, pts[1:])]
    linen -= bd.Compound(children=cuts)
    linen.label, linen.color = "screen linen", C.PARCHMENT
    return [frame, linen]


# ---- portraits ------------------------------------------------------------------------------------
def portrait(deg, zc, tilt, flat=False):
    """A frame with a flat back 2 mm off the wall (a 2 mm foam pad holds it), so it prints face up."""
    w, h = PHOTO
    bw, dep = FRAME
    back = FRAME_BACK
    f = bd.Box(dep - back, w + 2 * bw, h + 2 * bw, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)).moved(bd.Location((back, 0, 0)))
    f = bd.chamfer(f.edges().group_by(bd.Axis.X)[-1], 1.2)                                   # moulded front edge
    if (deg, zc, tilt) == PORTRAITS[CREST[0]]:                                               # a carved crest on the older one
        cw, chh = CREST[1], CREST[2]
        crest = bd.extrude(bd.make_face(bd.Polyline((0, -cw / 2, 0), (0, cw / 2, 0), (0, cw / 4, chh * 0.7), (0, 0, chh), (0, -cw / 4, chh * 0.7), close=True)), dep - back, dir=(1, 0, 0))
        f += crest.moved(bd.Location((back, 0, h / 2 + bw - 0.01)))
    f -= bd.Box(2.0, w + 3.2, h + 3.2, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)).moved(bd.Location((dep - 0.8, 0, 0)))   # the slip, a step in
    f -= bd.Box(3.0, w, h, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)).moved(bd.Location((dep - 1.8, 0, 0)))             # photo recess, 1 mm deeper
    f = f.rotate(bd.Axis.X, tilt)
    loc = _local(W.R_IN, deg, zc)
    p = C.clip_to_wall(loc * f)
    if flat:                                                   # back on the plate, photo recess up
        p = (loc.inverse() * p).rotate(bd.Axis.X, -tilt).rotate(bd.Axis.Y, -90)
        p = p.moved(bd.Location((0, 0, -p.bounding_box().min.Z)))
    p.label, p.color = "portrait frame", C.WOOD
    return p


def portraits():
    return [portrait(*p) for p in PORTRAITS]


# ---- map table and crate (disc) -------------------------------------------------------------------
def map_table():
    t = TABLE
    zt = t["h"]
    top = bd.Box(t["u1"] - t["u0"], t["depth"], t["top_t"], align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((t["u0"], 0, zt)))
    top = bd.chamfer(top.edges().group_by(bd.Axis.Z)[-1], 0.5)
    top -= bd.Box(t["u1"] - 2.0, t["depth"] - 3.0, 0.6, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0.5, 0, zt + t["top_t"])))   # map recess
    ped = bd.Cylinder(3.0, zt, align=C.Z)
    ped += bd.chamfer(bd.Box(16, 4, 2.5, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 0.8)
    ped += bd.chamfer(bd.Box(4, 12, 2.5, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 0.8)
    leg = bd.Box(3.0, 3.0, zt, align=C.Z).moved(bd.Location((t["leg2"], 0, 0)))
    leg += bd.Box(3.0, 10.0, 2.0, align=C.Z).moved(bd.Location((t["leg2"], 0, 0)))
    stretcher = bd.Box(t["leg2"], 2.4, 2.4, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((0, 0, 6.0)))
    lantern = bd.chamfer(bd.Box(5.5, 5.5, 6.0, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 1.2).moved(bd.Location((0, 0, zt + t["top_t"])))
    lantern -= bd.Cylinder(1.3, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0, 0, zt + t["top_t"] + 6.0)))
    for a in (0, 90):                                                                                    # its windows
        lantern -= bd.Box(1.0, 7, 2.6, align=C.Z).rotate(bd.Axis.Z, a).moved(bd.Location((0, 0, zt + t["top_t"] + 1.3)))
    p = top + ped + leg + stretcher + lantern
    p -= C.wire_down(0, 0, zt + t["top_t"] + 3.5)
    # local u runs round the room (anticlockwise), so the table's long side reaches away from the stair
    p = bd.Location((0, 0, 0), (0, 0, 90)) * p
    p = C.at(C.CHANNEL_R, TABLE_AT, C.TOP, face="in") * p
    p.label, p.color = "map table", C.WOOD
    return p


FRAME_PEGS = 4


def map_sheet(scroll=True):
    t = TABLE
    s = bd.Box(t["u1"] - 2.4, t["depth"] - 3.4, 0.6, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((0.7, 0, t["h"] + t["top_t"] - 0.6)))
    for (u0, v0), (u1, v1) in zip(COAST, COAST[1:]):
        L = math.hypot(u1 - u0, v1 - v0)
        g = bd.Box(L + 0.5, 0.5, 0.6).rotate(bd.Axis.Z, math.degrees(math.atan2(v1 - v0, u1 - u0)))
        s -= g.moved(bd.Location(((u0 + u1) / 2 + 0.7, (v0 + v1) / 2, t["h"] + t["top_t"])))
    if scroll:                                     # the chart's far end is still rolled: a curl, hollow at the ends
        rr, L = 1.4, t["depth"] - 3.4
        u = t["u1"] - 1.7 - rr
        zc = t["h"] + t["top_t"] + rr - 0.2
        roll = bd.Cylinder(rr, L, rotation=(90, 0, 0)).moved(bd.Location((u, 0, zc)))
        roll &= bd.Box(2 * rr, L, 2 * rr - 0.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((u, 0, zc + rr)))
        for side in (-1, 1):
            roll -= bd.Cylinder(0.55, 1.2, rotation=(90, 0, 0)).moved(bd.Location((u + 0.2, side * (L / 2 - 0.6), zc + 0.1)))
        s += roll
    s = C.at(C.CHANNEL_R, TABLE_AT, C.TOP, face="in") * (bd.Location((0, 0, 0), (0, 0, 90)) * s)
    s.label, s.color = "map", C.PARCHMENT
    return s


def plate_crate():
    c = CRATE
    l, w, h = c["size"]
    b = bd.Box(l, w, h, align=C.Z)
    b -= bd.Box(l - 2.4, w - 2.4, h, align=C.Z).moved(bd.Location((0, 0, 1.6)))
    for x in c["plates"]:                                                                             # glass plates on edge
        b += bd.Box(0.8, w - 3.0, h + 1.2 - abs(x) * 0.25, align=C.Z).moved(bd.Location((x, 0, 1.6)))
    b = C.at(c["r"], c["deg"], C.TOP, face="in") * b.rotate(bd.Axis.Z, c["turn"])
    b.label, b.color = "plate crate", C.WOOD
    return b


def disc_props():
    return [map_table(), map_sheet(), plate_crate()]


def wall_props():
    return [lens_boss(), lens(), lens_ring()] + screen() + portraits()


hx, hy = C.up_hole(TABLE_AT)
_lantern_top = C.TOP + TABLE["h"] + TABLE["top_t"] + 4.5
LED_PATHS = [[(hx, hy, _lantern_top), (hx, hy, 0.0)]]
WALL_LED_PATHS = [[C.polar(W.R_IN - BOSS["face"] + 3.0, LENS_AT) + (LENS_Z,), C.polar((W.R_IN + W.R_OUT) / 2, LENS_AT) + (LENS_Z,)]]
LED_COUNT = 2


@model
def obscura_01_lens_port():
    return bd.Compound(children=[lens_boss(), lens(), lens_ring()])


@model
def obscura_02_screen():
    return bd.Compound(children=screen())


@model
def obscura_03_portraits():
    return bd.Compound(children=portraits())


@model
def obscura_print_portraits():
    a = portrait(*PORTRAITS[0], flat=True)
    b = portrait(*PORTRAITS[1], flat=True)
    return bd.Compound(children=[a, b.moved(bd.Location((0, a.bounding_box().size.Y + 6.0, 0)))])


@model
def obscura_04_map_table():
    return bd.Compound(children=[map_table(), map_sheet(), plate_crate()])


def obscura_props():
    return disc_props() + wall_props()


@model
def floor3():
    return C.floor_model(N, disc_props(), wall_props())


if __name__ == "__main__":
    obscura_01_lens_port()
    obscura_02_screen()
    obscura_03_portraits()
    obscura_print_portraits()
    obscura_04_map_table()
    floor3()
