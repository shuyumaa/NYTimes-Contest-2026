"""The Dungeon, dressed (Opening). Dim red and torch flicker.

The cellar (tower/cellar.py) is fixed, so everything here is fixed too. On its back wall: an iron
strap across the wire conduit carrying two torch sconces (flicker LEDs, wired inside the strap and
straight back into the conduit) and a chain with a cuff; a second, broken chain from an eye bolt
over the tomb. The portcullis is the cellar's own lintel. Outside, on the table in front of the
gate: the Faceless Seer's throne, with a seat for its Ø60 base.

Check: cad run tests/check_rooms_34.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build123d as bd  # noqa: E402
from cad import model  # noqa: E402

from rooms import common as C  # noqa: E402
import spec as S  # noqa: E402
import wall as W  # noqa: E402
import cellar as CE  # noqa: E402
import stair as ST  # noqa: E402

ROOM = "Dungeon"
FLAME = "#ffb04a"

# ---- the torch strap ------------------------------------------------------------------------------
STRAP_R = (107.0, W.R_IN)
STRAP_A = (115.5, 154.0)
STRAP_Z = (30.0, 36.0)
WIRE_Z = W.TAPS[0][0]                     # 33: the cellar's tap into the conduit
WIRE_R = 110.0
RIVETS = [117.5, 126.0, 131.5, 142.0, 152.0]
SCONCES = (121.0, 149.0)
CUP_R = 109.5
CUP = [(0, 0), (2.0, 0), (2.0, 0.8), (3.3, 2.1), (3.3, 4.4), (2.9, 4.8), (0, 4.8)]   # (r, z) on the strap top
POCKET = (1.25, 2.6)

# ---- chains: (deg, eye z, links, cuff?) ---------------------------------------------------------
CHAIN_R = 108.6
CHAIN_WIRE = 1.3
LINK = (6.6, 4.4)                         # outside length and width; pitch = length − 2 × wire
CHAINS = [(135.0, STRAP_Z[0], 4, True), (163.0, 41.0, 5, False)]
EYE_BOLT = (163.0, 41.0)

# ---- throne (outside, on the table) ---------------------------------------------------------------
THRONE_AT = (-178.0, -96.0, -35.0)        # x, y, which way the Seer faces (deg)
SEAT_H, SEAT_RECESS = 26.0, 2.5
SEAT = (70.0, 80.0)                       # depth (x) × width (y)
BACK = dict(x=(-47.0, -35.0), w=78.0, eave=84.0, apex=101.0)
ARMS = dict(x=(-35.0, 17.0), y=(31.5, 40.0), top=41.0)
BACK_RUNES = (["void", "mirror", "echo", "void"], ["ask", "void", "answer"])
ROOTS = [                                 # cables/roots gripping the seat front, drawn by eye (y, z) on the x = 35 face
    [(-24.0, 25.5), (-25.5, 18.0), (-21.0, 11.0), (-23.5, 4.5)],
    [(6.0, 25.5), (9.5, 19.5), (7.0, 13.0), (11.0, 6.0), (9.0, 4.5)],
    [(28.0, 25.5), (24.5, 16.0), (27.0, 8.5)],
]


def cellar_tapped():
    return CE.cellar_base()


# ---- strap and sconces ----------------------------------------------------------------------------
def strap():
    a0, a1 = STRAP_A
    z0, z1 = STRAP_Z
    s = C.band(STRAP_R[0], STRAP_R[1] + 1, a0, a1, z0, z1)
    s = bd.chamfer(s.edges().filter_by(bd.GeomType.CIRCLE).group_by(bd.Axis.Z)[-1].sort_by(bd.SortBy.RADIUS)[0], 0.6)
    for a in RIVETS:
        s += C.at(STRAP_R[0], a, (z0 + z1) / 2, face="in") * bd.Cylinder(0.8, 0.5, rotation=(0, 90, 0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    s -= C.band(WIRE_R - 0.8, WIRE_R + 0.8, SCONCES[0], SCONCES[1], WIRE_Z - 0.8, WIRE_Z + 0.8)       # the wire runs inside
    s -= bd.Cylinder(0.8, 4.0, rotation=(0, 90, 0)).moved(bd.Location((WIRE_R + 1.6, 0, WIRE_Z))).rotate(bd.Axis.Z, W.CONDUIT_AT)
    for a in SCONCES:
        cup = bd.revolve(bd.make_face(bd.Polyline(*[(r, 0, z) for r, z in CUP], close=True)), bd.Axis.Z, 360)
        cup -= bd.Cylinder(POCKET[0], POCKET[1], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0, 0, CUP[-1][1])))
        x, y = C.polar(CUP_R, a)
        s += cup.moved(bd.Location((x, y, z1)))
        s -= bd.Cylinder(0.8, z1 + CUP[-1][1] - POCKET[1] - WIRE_Z + 0.8, align=C.Z).moved(bd.Location((x, y, WIRE_Z - 0.8)))
    ex, ey = C.polar(CHAIN_R, CHAINS[0][0])                      # an eye under the strap for the chain
    eye = bd.Cylinder(1.6, 2.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((ex, ey, z0)))
    s += eye
    s -= chain(*CHAINS[0])                                         # the first link threads the eye: notch for it
    s = C.clip_to_wall(s)
    s.label, s.color = "torch strap", C.IRON
    return s


def flames():
    out = []
    for a in SCONCES:
        prof = [(0, 0), (1.6, 0), (1.8, 1.4), (1.5, 3.2), (0.7, 5.0), (0, 6.2)]
        f = bd.revolve(bd.make_face(bd.Polyline(*[(r, 0, z) for r, z in prof], close=True)), bd.Axis.Z, 360)
        f -= bd.Cylinder(0.9, 1.0, align=C.Z)                        # sits over the LED
        x, y = C.polar(CUP_R, a)
        f = f.moved(bd.Location((x, y, STRAP_Z[1] + CUP[-1][1])))
        f.label, f.color = "torch flame", FLAME
        out.append(f)
    return out


# ---- chains ---------------------------------------------------------------------------------------
def _link(edge, length=LINK[0], width=LINK[1], wire=CHAIN_WIRE):
    """A link with its long axis vertical; edge=True: in the radial plane, else parallel to the wall."""
    ring = bd.SlotOverall(length, width, rotation=90) - bd.SlotOverall(length - 2 * wire, width - 2 * wire, rotation=90)
    plane = bd.Plane.XZ if edge else bd.Plane.YZ
    return bd.extrude(plane * ring, amount=wire / 2, both=True)


def chain(deg, z_eye, n, cuff):
    pitch = LINK[0] - 2 * CHAIN_WIRE
    parts = []
    zc = z_eye - LINK[0] / 2 + CHAIN_WIRE                     # first link hangs from the eye
    for i in range(n):
        parts.append(_link(edge=i % 2 == 0).moved(bd.Location((0, 0, zc - i * pitch))))
    last = zc - (n - 1) * pitch - LINK[0] / 2
    if cuff:                                                   # an open cuff, hanging across the last link
        r = 3.4
        c = bd.Cylinder(r, CHAIN_WIRE, rotation=(90, 0, 0)) - bd.Cylinder(r - CHAIN_WIRE, CHAIN_WIRE + 1, rotation=(90, 0, 0))
        c -= bd.Box(2.2, 4, 3).moved(bd.Location((0.8, 0, -r)))
        parts.append(c.moved(bd.Location((0, 0, last - r + 2 * CHAIN_WIRE))))
    else:                                                      # broken: the last link is cut through
        parts[-1] = parts[-1] - bd.Box(6, 6, 1.0).moved(bd.Location((0, 0, last + 1.0)))
    ch = C.at(CHAIN_R, deg, 0.0, face="in") * bd.Compound(children=parts)
    return ch


def chains():
    out = []
    for deg, z, n, cuff in CHAINS:
        out.append(chain(deg, z, n, cuff))
    eb_a, eb_z = EYE_BOLT
    bolt = bd.Box(4.0, 5.0, 5.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((-1.0, 0, 0)))
    bolt += bd.Cylinder(1.6, 1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((W.R_IN - CHAIN_R, 0, 0)))
    bolt = C.clip_to_wall(C.at(W.R_IN, eb_a, eb_z, face="in") * bolt)
    parts = [bolt] + out
    fused = parts[0]
    for p in parts[1:]:
        fused += p
    fused.label, fused.color = "chains", C.IRON
    return fused


# ---- throne ---------------------------------------------------------------------------------------
def _throne_loc():
    x, y, yaw = THRONE_AT
    return bd.Location((x, y, 0), (0, 0, yaw))


def _groove(face_x, p0, p1, depth=0.6, w=1.0):
    (y0, z0), (y1, z1) = p0, p1
    L = math.hypot(y1 - y0, z1 - z0)
    g = bd.Box(2 * depth, L + w, w).rotate(bd.Axis.X, math.degrees(math.atan2(z1 - z0, y1 - y0)))
    return g.moved(bd.Location((face_x, (y0 + y1) / 2, (z0 + z1) / 2)))


def throne():
    sd, sw = SEAT
    t = bd.chamfer(bd.Box(sd + 16, sw + 8, 4.0, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 1.0).moved(bd.Location((2, 0, 0)))  # dais
    seat = bd.Box(sd, sw, SEAT_H - 4.0, align=C.Z).moved(bd.Location((0, 0, 4.0)))
    seat = bd.chamfer(seat.edges().group_by(bd.Axis.Z)[-1], 1.2)
    t += seat
    b = BACK
    back = bd.Box(b["x"][1] - b["x"][0], b["w"], b["apex"] - 4.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((b["x"][0], 0, 4.0)))
    rise = b["apex"] - b["eave"]
    ang = math.degrees(math.atan2(rise, b["w"] / 2))
    for side in (-1, 1):                                       # the gable
        cut = bd.Box(40, 120, 60, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).rotate(bd.Axis.X, -side * ang)
        back -= cut.moved(bd.Location((b["x"][0] + 6, side * b["w"] / 2, b["eave"])))
    t += back
    for side in (-1, 1):
        arm = bd.Box(ARMS["x"][1] - ARMS["x"][0], ARMS["y"][1] - ARMS["y"][0], ARMS["top"] - SEAT_H,
                     align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN)).moved(bd.Location((ARMS["x"][0], ARMS["y"][0], SEAT_H)))
        arm = bd.chamfer(arm.edges().group_by(bd.Axis.Z)[-1], 1.0)
        if side < 0:
            arm = arm.mirror(bd.Plane.XZ)
        t += arm
    t -= bd.Cylinder(S.BOSS_BASE_D / 2 + S.FIT["rotate"], SEAT_RECESS + 1, align=C.Z).moved(bd.Location((0, 0, SEAT_H - SEAT_RECESS)))
    front = bd.Plane(origin=(b["x"][1], 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    for word, y in zip(BACK_RUNES, (-14.0, 14.0)):
        t -= bd.Compound(children=C.rune_cuts(word, front.offset(0).shift_origin((b["x"][1], y, SEAT_H + 6)), scale=1.1, pitch=12.0))
    for root in ROOTS:
        t -= bd.Compound(children=[_groove(sd / 2, p, q) for p, q in zip(root, root[1:])])
    star = []                                                  # on the back, where only the curious look
    for k in range(4):
        L = 13.0 if k % 2 == 0 else 9.0
        ray = bd.extrude(bd.make_face(bd.Polyline((0, -1.6, 0), (0, 1.6, 0), (0, 0, L), close=True)).rotate(bd.Axis.X, 0), 1.2, dir=(-1, 0, 0))
        star.append(ray.rotate(bd.Axis.X, 90 * k).moved(bd.Location((b["x"][0] + 0.6, 0, 66.0))))
    t -= bd.Compound(children=star)
    t = _throne_loc() * t
    t.label, t.color = "throne", C.STONE
    return t


_seat_world = _throne_loc() * bd.Location((0, 0, SEAT_H - SEAT_RECESS))
THRONE_SEAT = tuple(_seat_world.position)


def dungeon_props():
    return [CE.lintel(), strap(), chains()] + flames() + [throne()]


def _arc(a0, a1, r, z, step=2.0):
    n = max(1, int(abs(a1 - a0) / step))
    return [C.polar(r, a0 + (a1 - a0) * i / n) + (z,) for i in range(n + 1)]


WALL_LED_PATHS = []
for _a in SCONCES:
    _top = STRAP_Z[1] + CUP[-1][1] - POCKET[1] + 0.6
    WALL_LED_PATHS.append([C.polar(CUP_R, _a) + (_top,), C.polar(CUP_R, _a) + (WIRE_Z,)] + _arc(_a, W.CONDUIT_AT, WIRE_R, WIRE_Z)
                          + [C.polar((W.R_IN + W.R_OUT) / 2, W.CONDUIT_AT) + (WIRE_Z,)])
LED_COUNT = 2


@model
def dungeon_01_torch_strap():
    return bd.Compound(children=[strap()] + flames())


@model
def dungeon_02_chains():
    return chains()


@model
def dungeon_03_throne():
    return throne()


@model
def cellar_dressed():
    kids = [cellar_tapped(), ST.cellar_stair()] + dungeon_props()
    return bd.Compound(children=kids)


if __name__ == "__main__":
    dungeon_01_torch_strap()
    dungeon_02_chains()
    dungeon_03_throne()
    cellar_dressed()
