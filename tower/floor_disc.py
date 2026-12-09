"""Floor disc (Task 3): the turning floor of every room.

It carries its room's props and stair and turns on its hub inside the fixed stone wall. From the
top: 8 sockets for pieces, the stone column base, the hole the stair from below comes up through.
From below: the hub pocket, the click/socket magnets, a battery bay and hidden wire channels.
Prints top-up on the smooth plate. Check: cad model dfm "$ID" --process printing --technology fdm --material pla
"""
import math
import build123d as bd
from cad import model

import spec as S
from hub import SCREW_R, SCREW_ANG, MAG_POCKET, LIP_BORE, SHAFT_D

STONE = "#8a8780"        # PLA Matte Ash Grey
PETG = "#3b3d42"
CENTRE_HOLE = LIP_BORE + 0.5            # the collar neck of the floor above passes through
COLLAR_BORE = SHAFT_D + 1.0             # through the column base: the next collar's 45° step and shaft (0.5 a side)
SOCKET_DEPTH = 2.0                      # 6 - 2 - 3.2 magnet = 0.8 mm skin
SOCKET_ANG0 = 22.5                      # sockets sit between the click angles
HOLE_SPAN = 34.0                        # degrees of the stair hole
BAY_AT = 90.0                           # battery bay at the back, away from the camera
BAY_IN = (36.0, 27.0, 10.0)             # cavity for a switched CR2032 holder
BAY_WALL = 2.0
BAY_R = 45.0                            # bay centre radius
CHANNEL_R, CHANNEL = 95.0, (2.0, 2.0)   # underside ring groove for wires (width, depth)
UP_HOLES = (60.0, 90.0, 120.0)          # where wires come up, under the back props
Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)


def _at(r, deg, z=0.0):
    a = math.radians(deg)
    return bd.Location((r * math.cos(a), r * math.sin(a), z))


def _bay_xy():
    return _at(BAY_R, BAY_AT)


# Flagstone joints, laid by hand: (r_from, r_to, angle) radial joints and full arcs at radius r.
# Radials sit between the sockets, a few degrees off the even spacing, the way real slabs fall.
FLAG_ARCS = [40.0, 88.0, 99.5]
FLAG_RADIALS = (
    [(31, 40, a) for a in (8, 52, 97, 141, 188, 233, 279, 322)]
    + [(40, 88, a) for a in (3, 47, 88, 136, 181, 224, 271, 317)]
    + [(88, 99.5, a) for a in (12, 33, 61, 79, 104, 127, 152, 170, 199, 216, 247, 263, 294, 308, 339, 355)]
    + [(99.5, 112, a) for a in (2, 24, 47, 70, 91, 116, 139, 161, 183, 207, 231, 255, 279, 301, 326, 348)]
)
FLAG_JOINT = (0.9, 0.5)        # width, depth: a V groove


# ---- components, in the order a person adds them ---------------------------------
def plate():
    p = bd.Cylinder(S.FLOOR_D / 2, S.DISC_T, align=Z)
    p = bd.chamfer(p.edges().sort_by(bd.Axis.Z)[-1], 0.8)    # worn top edge
    p = bd.chamfer(p.edges().sort_by(bd.Axis.Z)[0], 0.4)     # foot chamfer on the bed
    return p


def column_base():
    """Stone foot of the central column: a stepped plinth (gives the hub inserts their depth)."""
    b = bd.Cylinder(S.COLUMN_BASE_D / 2, 4.0, align=Z).moved(bd.Location((0, 0, S.DISC_T - 0.2)))
    b = bd.chamfer(b.edges().sort_by(bd.Axis.Z)[-1], 1.5)
    step = bd.Cylinder(S.COLUMN_BASE_D / 2 - 6, 1.6, align=Z).moved(bd.Location((0, 0, S.DISC_T + 3.8)))
    return b + step


def flagstones():
    """V-grooved joints between floor slabs (top face)."""
    w, d = FLAG_JOINT
    top = S.DISC_T
    cuts = []
    for r in FLAG_ARCS:
        v = bd.make_face(bd.Polyline((r - w / 2, 0, top + 0.1), (r, 0, top - d), (r + w / 2, 0, top + 0.1), close=True))
        cuts.append(bd.revolve(v, bd.Axis.Z, 360))
    for r0, r1, a in FLAG_RADIALS:
        v = bd.make_face(bd.Polyline((0, -w / 2, top + 0.1), (0, 0, top - d), (0, w / 2, top + 0.1), close=True))
        cuts.append(bd.extrude(v, r1 - r0, dir=(1, 0, 0)).moved(bd.Location((r0, 0, 0))).rotate(bd.Axis.Z, a))
    return cuts


def _socket_recess():
    """Ø33 × 2 recess with a worn 0.6 mm 45° rim."""
    r, d = S.SOCKET_D / 2, SOCKET_DEPTH
    prof = bd.make_face(bd.Polyline((0, 0, S.DISC_T - d), (r, 0, S.DISC_T - d), (r, 0, S.DISC_T - 0.6),
                                    (r + 0.6, 0, S.DISC_T), (r + 0.6, 0, S.DISC_T + 1), (0, 0, S.DISC_T + 1), close=True))
    return bd.revolve(prof, bd.Axis.Z, 360)


def socket_cuts():
    cuts = []
    for k in range(S.SOCKETS):
        loc = _at(S.SOCKET_R, SOCKET_ANG0 + 45 * k)
        rec = _socket_recess()
        mag = bd.Cylinder(MAG_POCKET[0] / 2, MAG_POCKET[1], align=Z)
        cuts += [rec.moved(loc), mag.moved(loc)]
    return cuts


def stair_hole(hole_k):
    ring = bd.Cylinder(S.STAIR_BAND[1], S.DISC_T + 2, align=Z) - bd.Cylinder(S.STAIR_BAND[0], S.DISC_T + 2, align=Z)
    a0 = S.click_angle(hole_k) - HOLE_SPAN / 2
    wedge = bd.extrude(bd.make_face(bd.Polyline(
        (0, 0), *[(130 * math.cos(math.radians(a0 + t)), 130 * math.sin(math.radians(a0 + t))) for t in (0, HOLE_SPAN / 2, HOLE_SPAN)],
        close=True)), S.DISC_T + 2)
    return (ring & wedge).moved(bd.Location((0, 0, -1)))


def hub_seat():
    """The hub is centred by its 4 screws alone (a pocket here was a 52 mm bridge on the bed face)."""
    cuts = [bd.Cylinder(CENTRE_HOLE / 2, 20, align=Z)]
    for ang in SCREW_ANG:                                   # M3 heat-set inserts, 6.5 deep
        cuts.append(bd.Cylinder(2.0, 6.5, align=Z).moved(_at(SCREW_R, ang)))
    return cuts


def wire_channels():
    """Underside only: a ring groove near the back props, a run to the bay, and 3 holes up."""
    ring = bd.Cylinder(CHANNEL_R + CHANNEL[0] / 2, CHANNEL[1], align=Z) - bd.Cylinder(CHANNEL_R - CHANNEL[0] / 2, CHANNEL[1], align=Z)
    run = bd.Box(CHANNEL[0], CHANNEL_R - BAY_R, CHANNEL[1], align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).moved(
        bd.Location((0, BAY_R, 0)))
    return ring + run


def up_holes():
    return [bd.Cylinder(1.5, S.DISC_T + 1, align=Z).moved(_at(CHANNEL_R, a)) for a in UP_HOLES]


def bay_inserts():
    loc = _bay_xy()
    return [bd.Cylinder(2.0, 4.0, align=Z).moved(loc * bd.Location((sx * (BAY_IN[0] / 2 + BAY_WALL + 3), 0, 0)))
            for sx in (-1, 1)]


def collar_bore():
    """Floors 1-3: the collar of the floor above stands in the column base (found by the Task 8 assembly)."""
    return bd.Cylinder(COLLAR_BORE / 2, 10.0, align=Z).moved(bd.Location((0, 0, S.DISC_T - 0.2)))


def floor_disc(hole_k: int, *, bay: str = "cr2032", collar_above: bool = True) -> bd.Part:
    d = plate() + column_base()
    d -= bd.Compound(children=flagstones())
    d -= socket_cuts() + hub_seat() + [stair_hole(hole_k), wire_channels()] + up_holes() + bay_inserts()
    if collar_above:
        d -= collar_bore()
    d.label, d.color = "floor", STONE
    return d


# ---- battery bay: a separate PETG cradle screwed under the disc --------------------
def battery_bay():
    ox, oy, oz = BAY_IN[0] + 2 * BAY_WALL, BAY_IN[1] + 2 * BAY_WALL, BAY_IN[2] + BAY_WALL
    box = bd.Box(ox, oy, oz, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    box -= bd.Box(BAY_IN[0], BAY_IN[1], BAY_IN[2], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
        bd.Location((0, 0, -BAY_WALL)))                       # open at the bottom: the lid closes it
    tabs = [bd.Box(8, 10, 3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
        bd.Location((sx * (ox / 2 + 3), 0, 0))) - bd.Cylinder(1.7, 3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
        bd.Location((sx * (ox / 2 + 3), 0, 0))) for sx in (-1, 1)]
    box = box + tabs
    box -= bd.Box(4, 6, 3, align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MAX)).moved(bd.Location((0, oy / 2, 0)))  # wire exit to the channel
    box = box.rotate(bd.Axis.Z, BAY_AT - 90).moved(_bay_xy())
    box.label, box.color = "battery bay", PETG
    return box


def bay_lid():
    ox, oy = BAY_IN[0] + 2 * BAY_WALL, BAY_IN[1] + 2 * BAY_WALL
    z = -(BAY_IN[2] + BAY_WALL)
    lid = bd.Box(ox, oy, 1.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0, 0, z)))
    lid += bd.Box(BAY_IN[0] - 0.4, BAY_IN[1] - 0.4, 1.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
        bd.Location((0, 0, z)))                                # locating lip inside the cavity
    lid -= bd.Box(BAY_IN[0] - 4, BAY_IN[1] - 4, 1.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
        bd.Location((0, 0, z)))
    lid = lid.rotate(bd.Axis.Z, BAY_AT - 90).moved(_bay_xy())
    lid.label, lid.color = "bay lid", PETG
    return lid


# ---- staged models ------------------------------------------------------------------
def _named(p, name, color=STONE):
    p.label, p.color = name, color
    return p


@model
def disc_00_plan():
    """Plan-view sketch: outline, column base, socket ring, stair band."""
    f = bd.Circle(S.FLOOR_D / 2) - bd.Circle(S.FLOOR_D / 2 - 1)
    f += bd.Circle(S.COLUMN_BASE_D / 2) - bd.Circle(S.COLUMN_BASE_D / 2 - 1)
    for k in range(S.SOCKETS):
        f += (bd.Circle(S.SOCKET_D / 2) - bd.Circle(S.SOCKET_D / 2 - 0.8)).moved(_at(S.SOCKET_R, SOCKET_ANG0 + 45 * k))
    for r in S.STAIR_BAND:
        f += bd.Circle(r + 0.4) - bd.Circle(r - 0.4)
    f = bd.Compound(children=[f])
    f.label, f.color = "floor plan sketch", "#2b2b2b"
    return f


@model
def disc_01_plate():
    return _named(plate(), "floor")


@model
def disc_02_column_base():
    return _named(plate() + column_base(), "floor")


@model
def disc_03_sockets():
    return _named(plate() + column_base() - socket_cuts(), "floor")


@model
def disc_03b_flagstones():
    return _named(plate() + column_base() - bd.Compound(children=flagstones()) - socket_cuts(), "floor")


@model
def disc_04_stair_hole():
    return _named(plate() + column_base() - socket_cuts() - stair_hole(0), "floor")


@model
def disc_05_underside():
    return floor_disc(0)


@model
def floor_disc_test():
    return bd.Compound(children=[floor_disc(0), battery_bay(), bay_lid()], label="floor_disc_test")


if __name__ == "__main__":
    disc_00_plan()
    disc_01_plate()
    disc_02_column_base()
    disc_03_sockets()
    disc_03b_flagstones()
    disc_04_stair_hole()
    disc_05_underside()
    floor_disc_test()
