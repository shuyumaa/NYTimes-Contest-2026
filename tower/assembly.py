"""The whole Tower of 2026, stacked (Task 8).

What stands still: the Dungeon (cellar, its stair, its props, the throne outside), the steel spindle,
the four wall sections with the props glued to them, the collars of floors 2–4 (grub-screwed to the
spindle) and the lift-off roof crown.

What turns: each floor — its disc, its stair, the props standing on it, the PETG hub screwed under
it and the 608's outer race pressed into the hub. Each floor is a revolute joint on the spindle,
`floor1` … `floor4`, with 8 click positions (0–315° in 45° steps). Mechanism states:
`f<n>_k<k>` (one floor at one click, the others as built) and `all_k<k>`.

Coordinates are world: the cellar's underside at z 0, the camera on −Y.

Check: cad run tests/check_tower.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build123d as bd  # noqa: E402
from cad import model  # noqa: E402
from cad.build123d import animation, mechanism_state, posed  # noqa: E402

import spec as S  # noqa: E402
import hub as H  # noqa: E402
import cellar as CE  # noqa: E402
import roof as RF  # noqa: E402
import stair as ST  # noqa: E402
from rooms import common as C  # noqa: E402
from rooms import hall_of_echoes as F1, scriptorium as F2, camera_obscura as F3, battlements as F4  # noqa: E402
from rooms import dungeon as DG  # noqa: E402

Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
ROOMS = {1: F1, 2: F2, 3: F3, 4: F4}
STEEL, BEARING = "#9aa0a6", "#c9ccd1"
COLUMN_GREY = "#7d7a74"                    # collars in grey PETG: they read as the tower's stone column

# The spindle: pressed into the newel, it stops under floor 4's plinth peg (which sits 1.5 mm above
# floor 4's underside). A 500 mm rod cut to length.
SPINDLE_Z = (CE.SPINDLE_BOTTOM, S.floor_z(4) - 0.5)
SPINDLE_LEN = SPINDLE_Z[1] - SPINDLE_Z[0]
# A 608 seated in the hub's pocket: outer race at the pocket's pressed size, so it reads as fitted.
BEARING_RING = (H.POCKET_D, S.SPINDLE_D, S.BEARING_W)

# The lens, as the A7 IV with the 24-70 at 24 mm sees each floor: 210 mm in front of the open edge,
# level with the room's middle, aimed at the axis.
LENS_MM = 24.0
LENS_BACK = 210.0
LENS_EYE = S.DISC_T + 40.0                 # above the floor's underside
ROOM_CENTRE_R = 25.0                       # the sight line must reach this close to the axis
# The click each floor is filmed at: its stair and tall props turned out of the lens's way.
FILM_CLICKS = {1: 2, 2: 1, 3: 1, 4: 2}


def lens_camera(n):
    z = S.floor_z(n) + LENS_EYE
    return (0.0, -(S.FLOOR_D / 2 + LENS_BACK), z), (0.0, 0.0, z)


def _up(shape, z):
    return shape.moved(bd.Location((0, 0, z)))


def spindle():
    s = bd.Cylinder(S.SPINDLE_D / 2, SPINDLE_LEN, align=Z).moved(bd.Location((0, 0, SPINDLE_Z[0])))
    s.label, s.color = "spindle", STEEL
    return s


def bearing():
    od, bore, w = BEARING_RING
    b = bd.Cylinder(od / 2, w, align=Z) - bd.Cylinder(bore / 2, w, align=Z)
    b.label, b.color = "608 bearing", BEARING
    return b


def rotating_parts(n):
    """Floor n's turning parts at click 0, in the floor's own frame (z 0 = disc underside)."""
    hub_z = -H.HUB_H
    kids = [C.disc_for(n), H.hub_body().moved(bd.Location((0, 0, hub_z))), bearing().moved(bd.Location((0, 0, hub_z)))]
    st = C.stair_for(n)
    if st is not None:
        kids.append(st)
    kids += list(ROOMS[n].disc_props())
    return kids


def rotating(n, k=0):
    """Floor n's turning parts, placed in the world at click k (for checks)."""
    a, z = S.click_angle(k), S.floor_z(n)
    return bd.Compound(children=[p.rotate(bd.Axis.Z, a).moved(bd.Location((0, 0, z))) for p in rotating_parts(n)])


def storey_fixed(n):
    """Floor n's wall section and the props glued to it, and the collar the floor turns on."""
    kids = [C.wall_for(n)] + list(ROOMS[n].wall_props())
    kids = [_up(k, S.floor_z(n)) for k in kids]
    if n >= 2:
        c = H.collar(H.COLLAR_H)
        c.color = COLUMN_GREY
        kids.append(_up(c, S.floor_z(n) - H.HUB_H - H.COLLAR_H))
    return bd.Compound(children=kids, label=f"walls {n}")


def dungeon():
    return bd.Compound(children=[DG.cellar_tapped(), ST.cellar_stair()] + DG.dungeon_props(), label="dungeon")


def crown():
    kids = [RF.roof()] + RF.pegs()
    return bd.Compound(children=[_up(k, S.floor_z(4)) for k in kids], label="roof")


def build_tower(ks=(0, 0, 0, 0)):
    axle = spindle()
    floors = []
    for n in range(1, 5):
        f = bd.Compound(children=[_up(p, S.floor_z(n)) for p in rotating_parts(n)], label=f"floor {n}")
        j = bd.RevoluteJoint(f"floor{n}", axle, axis=bd.Axis((0, 0, S.floor_z(n)), (0, 0, 1)),
                             angular_range=(0, S.click_angle(S.CLICKS - 1)))
        bd.RigidJoint(f"floor{n}", f, j.location)
        j.connect_to(f.joints[f"floor{n}"], angle=S.click_angle(ks[n - 1]))
        floors.append(f)
    kids = [dungeon(), axle] + floors + [storey_fixed(n) for n in range(1, 5)] + [crown()]
    t = bd.Compound(children=kids, label="tower of 2026")
    for n in range(1, 5):
        for k in range(S.CLICKS):
            mechanism_state(t, f"f{n}_k{k}", **{f"floor{n}": S.click_angle(k)})
    mechanism_state(t, "film", **{f"floor{n}": S.click_angle(FILM_CLICKS[n]) for n in range(1, 5)})
    for k in range(S.CLICKS):
        mechanism_state(t, f"all_k{k}", **{f"floor{n}": S.click_angle(k) for n in range(1, 5)})
    return t


@model
def tower():
    return build_tower()


@model
def tower_film():
    """The tower at its film pose: every floor turned so the lens sees into the room."""
    return posed(tower(), "film")


# ---- print files: each floor's own disc (its stair hole, stair pins and collar bore differ) ----------
@model
def disc_floor1():
    return C.disc_for(1)


@model
def disc_floor2():
    return C.disc_for(2)


@model
def disc_floor3():
    return C.disc_for(3)


@model
def disc_floor4():
    return C.disc_for(4)


EXPLODE_LIFT = 70.0                        # each storey rises this much more than the one below


@model
def tower_exploded():
    """The storeys lift apart, bottom to top, then turn to their clicks and settle back."""
    t = build_tower()
    show = animation(t, "lift_apart", duration=8)
    for n in range(1, 5):
        show.translation([f"floor {n}", f"walls {n}"], by=(0, 0, n * EXPLODE_LIFT), start=0.4 * n, end=2.0 + 0.4 * n)
    show.translation("roof", by=(0, 0, 5 * EXPLODE_LIFT), start=0.0, end=2.0)
    show.pose(at={3.5: "all_k0", 5.5: {"floor1": 90, "floor2": 225, "floor3": 45, "floor4": 180}})
    return t


if __name__ == "__main__":
    tower()
    tower_film()
    tower_exploded()
    for f in (disc_floor1, disc_floor2, disc_floor3, disc_floor4):
        f()
