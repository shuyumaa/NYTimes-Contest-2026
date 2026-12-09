"""Stairs: one curved stone flight per floor, and the short flight out of the Dungeon.

A flight stands on its floor's disc and climbs counter-clockwise. Its top step ends 0.5 mm under
the floor above, so that floor can still turn; when the two line up (one click in eight) the top
step sits right under the upper floor's stair hole and a piece can climb.

Every step is a solid block from the disc up (prints upright, nothing overhangs). Rises are equal,
as a mason would cut them; the treads were laid out by hand and are not.

Check: cad run tests/check_stairs.py ; cad model dfm "$ID" --process printing --technology fdm
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build123d as bd  # noqa: E402
from cad import model  # noqa: E402

import spec as S  # noqa: E402
import wall as W  # noqa: E402

STONE = "#8a8780"                    # PLA Matte Ash Grey, like the floors
STEP_R = (S.STAIR_BAND[0] + 2, S.STAIR_BAND[1] - 2)   # 84–104: 2 mm inside the hole above
TOP_GAP = 0.5                        # under the floor above
FLIGHT_RISE = S.FLOOR_H + S.RUN_GAP - S.DISC_T - TOP_GAP     # 84.0 from this disc's top
# Tread spans in degrees, bottom step first, set by eye. The top step is the widest: it is the landing.
STEP_SPANS = [21.0, 19.0, 22.0, 20.0, 18.0, 26.0]
WORN = {1: (0.4, 0.55), 2: (0.3, 0.4), 4: (0.5, 0.6)}   # step: (dish depth, share of the tread worn)
NOSING = 0.8
OUTER_COURSES = (11.5, 25.0, 38.5, 52.5, 66.0, 77.5)   # bed joints down the outer face, off the tread heights
PARAPET = (2.4, 9.0)                 # inner parapet: thickness, height above each tread
PIN = (1.9, 3.0)                     # locating pin holes (a 1.75 mm filament offcut) under bottom and top steps

# The Dungeon's own flight: from the cellar floor up to floor 1, on the right as the lens sees it.
CELLAR_STAIR_AT = 0.0
CELLAR_SPANS = [24.0, 21.0, 23.0, 26.0]


def _sector(r0, r1, a0, a1, z0, z1):
    prof = bd.make_face(bd.Polyline((r0, 0, z0), (r1, 0, z0), (r1, 0, z1), (r0, 0, z1), close=True))
    return bd.revolve(prof, bd.Axis.Z, a1 - a0).rotate(bd.Axis.Z, a0)


def _sector_2d(r0, r1, a0, a1):
    def pt(r, a):
        return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    edges = [bd.CenterArc((0, 0), r1, a0, a1 - a0), bd.Line(pt(r1, a1), pt(r0, a1)),
             bd.CenterArc((0, 0), r0, a1, a0 - a1), bd.Line(pt(r0, a0), pt(r1, a0))]
    return bd.make_face(bd.Wire(edges))


def _layout(top_at, spans, rise_total):
    """[(a0, a1, tread_z)] bottom step first; the top step is centred on top_at."""
    rise = rise_total / len(spans)
    a1 = top_at + spans[-1] / 2
    out = []
    for i in reversed(range(len(spans))):
        out.append((a1 - spans[i], a1, rise * (i + 1)))
        a1 -= spans[i]
    return list(reversed(out))


def flight_span(k):
    lay = _layout(S.click_angle(k), STEP_SPANS, FLIGHT_RISE)
    return lay[0][0], lay[-1][1]


def top_step_footprint(k):
    a0, a1, _ = _layout(S.click_angle(k), STEP_SPANS, FLIGHT_RISE)[-1]
    return _sector_2d(*STEP_R, a0, a1)


def aligned(lower_rot: int, upper_rot: int, k_lower: int, k_upper: int) -> bool:
    """True when the lower floor's stair (at click k_lower) is under the upper floor's hole (k_upper)."""
    return (k_lower + lower_rot - k_upper - upper_rot) % S.CLICKS == 0


# ---- stages -----------------------------------------------------------------------------------
def blockout(lay, base_z):
    """Stage 1: the whole flight as one ramp-shaped mass, to judge its sweep."""
    return _sector(*STEP_R, lay[0][0], lay[-1][1], base_z, base_z + lay[-1][2])


def steps(lay, base_z, nosing=True):
    body = None
    for i, (a0, a1, h) in enumerate(lay):
        blk = _sector(*STEP_R, 0, a1 - a0, base_z, base_z + h)
        if nosing:
            front = blk.edges().filter_by(bd.GeomType.LINE).filter_by(lambda e: abs(e.center().Z - (base_z + h)) < 1e-6
                                                                      and abs(e.center().Y) < 1e-6)
            blk = bd.chamfer(front, NOSING)                     # worn front edge of each tread
        blk = blk.rotate(bd.Axis.Z, a0)
        body = blk if body is None else body + blk
    return body


def wear(lay, base_z):
    cuts = []
    rm = (STEP_R[0] + STEP_R[1]) / 2
    for i, (depth, share) in WORN.items():
        if i >= len(lay) - 1:
            continue
        a0, a1, h = lay[i]
        half_r = (STEP_R[1] - STEP_R[0]) * share / 2
        am, half_a = (a0 + a1) / 2 + 1.5, (a1 - a0) * share / 2      # feet land a little past the middle
        dish = _sector(rm - half_r, rm + half_r, am - half_a, am + half_a, base_z + h - depth, base_z + h + 1)
        floor_edges = dish.edges().group_by(bd.Axis.Z)[0]
        cuts.append(bd.chamfer(floor_edges, depth * 0.75))          # soft rim: worn, not machined
    return cuts


def joints(lay, base_z):
    """A mortar joint where each stone of the flight meets the next, on the outer face."""
    cuts = [W._vertical_joint(STEP_R[1], a1, base_z, h - 0.6) for a0, a1, h in lay[:-1]]
    r = STEP_R[1]
    for z in OUTER_COURSES:
        if z < lay[-1][2] - 1:
            v = bd.make_face(bd.Polyline((r + 0.3, 0, base_z + z - 0.9), (r - 0.6, 0, base_z + z), (r + 0.3, 0, base_z + z + 0.9), close=True))
            cuts.append(bd.revolve(v, bd.Axis.Z, 360))
    return cuts


def parapet(lay, base_z):
    parts = []
    for a0, a1, h in lay[:-1]:                                   # none on the landing: the floor above turns there
        p = _sector(STEP_R[0], STEP_R[0] + PARAPET[0], a0, a1, base_z + h, base_z + h + PARAPET[1])
        top = p.edges().filter_by(bd.GeomType.CIRCLE).filter_by(lambda e: abs(e.center().Z - (base_z + h + PARAPET[1])) < 1e-6)
        parts.append(bd.chamfer(top, 0.6))
    return parts


def _pin_xy(lay):
    rm = (STEP_R[0] + STEP_R[1]) / 2
    return [(rm * math.cos(math.radians((a0 + a1) / 2)), rm * math.sin(math.radians((a0 + a1) / 2))) for a0, a1, _ in (lay[0], lay[-1])]


def pin_holes(lay, base_z, up=True):
    al = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN if up else bd.Align.MAX)
    return [bd.Cylinder(PIN[0] / 2, PIN[1], align=al).moved(bd.Location((x, y, base_z))) for x, y in _pin_xy(lay)]


def disc_pin_holes(k):
    """Cut these from the top of the disc the flight stands on."""
    return pin_holes(_layout(S.click_angle(k), STEP_SPANS, FLIGHT_RISE), S.DISC_T, up=False)


def _flight(lay, base_z, stage=5, with_pins=True):
    b = blockout(lay, base_z) if stage == 1 else steps(lay, base_z, nosing=stage >= 3)
    if stage >= 3:
        b -= bd.Compound(children=wear(lay, base_z) + joints(lay, base_z))
    if stage >= 4:
        b = b.fuse(*parapet(lay, base_z))
    if stage >= 5 and with_pins:
        b -= bd.Compound(children=pin_holes(lay, base_z))
    return b


def stair(k: int, stage: int = 5) -> bd.Part:
    s = _flight(_layout(S.click_angle(k), STEP_SPANS, FLIGHT_RISE), S.DISC_T, stage)
    s.label, s.color = "stair", STONE
    return s


def cellar_floor_pin_holes():
    from cellar import FLOOR_TOP
    rise = S.floor_z(1) - TOP_GAP - FLOOR_TOP
    return pin_holes(_layout(CELLAR_STAIR_AT, CELLAR_SPANS, rise), FLOOR_TOP, up=False)


def cellar_stair() -> bd.Part:
    from cellar import FLOOR_TOP
    rise = S.floor_z(1) - TOP_GAP - FLOOR_TOP
    s = _flight(_layout(CELLAR_STAIR_AT, CELLAR_SPANS, rise), FLOOR_TOP, 5)
    s.label, s.color = "cellar stair", W.CHARCOAL
    return s


@model
def stair_01_blockout():
    return stair(0, 1)


@model
def stair_02_steps():
    return stair(0, 2)


@model
def stair_03_worn():
    return stair(0, 3)


@model
def stair_04_parapet():
    return stair(0, 4)


@model
def stair_print_k0():
    """Upright on its own bed face."""
    s = stair(0)
    return s.moved(bd.Location((0, 0, -s.bounding_box().min.Z)))


@model
def stair_aligned_demo():
    """Two floors: floor 1 at click 0 with its stair at k=3, floor 2 turned so its hole (k=5) is above."""
    from floor_disc import floor_disc
    lower = floor_disc(7)
    st = stair(3)
    upper = floor_disc(5).rotate(bd.Axis.Z, S.click_angle(3 - 5)).moved(bd.Location((0, 0, S.FLOOR_H + S.RUN_GAP)))
    lower.label, upper.label = "floor 1", "floor 2"
    return bd.Compound(children=[lower, st, upper])


@model
def cellar_stair_model():
    return cellar_stair()


if __name__ == "__main__":
    stair_01_blockout()
    stair_02_steps()
    stair_03_worn()
    stair_04_parapet()
    stair_print_k0()
    stair_aligned_demo()
    cellar_stair_model()
