"""Bearing hub, collar and click positions (Task 2).

How the weight flows: floor disc -> 4 screws -> PETG hub -> hub lip -> 608 outer race -> balls ->
inner race -> collar top boss -> collar -> grub screw / spindle. The collar never turns (grub
screw); the hub turns around it. A magnet in the collar's flange meets 8 magnets in the hub's
underside: 8 clicks.

Built sketch-first: each solid is a half-section drawn on the XZ plane and revolved.
Check: cad model dfm "$ID" --process printing --technology fdm --material petg
"""
import math
import build123d as bd
from cad import model

import spec as S

PETG = "#3b3d42"     # hidden part, dark
# ---- hub -----------------------------------------------------------------------
HUB_D = 52.0
HUB_H = 12.0
POCKET_D = S.BEARING_D - 2 * S.FIT["press"]      # 21.80 press fit for the 608
LIP_BORE = 16.0
DISC_POCKET = (HUB_D + 0.4, 2.0)                   # the floor disc's pocket the hub sits in (centres it)
SCREW_R, SCREW_ANG = 21.0, (22.5, 112.5, 202.5, 292.5)  # between the click magnets
MAG_POCKET = (S.CLICK_MAG[0] + 0.2, S.CLICK_MAG[1] + 0.2)  # 6.2 x 3.2
# ---- collar ----------------------------------------------------------------------
BORE = S.SPINDLE_D + 2 * S.FIT["rotate"]          # 8.5
BOSS = (11.5, 1.0)          # touches only the bearing's inner race, never its seal
NECK = (14.0, 13.0)         # passes through the floor below's Ø16 lip and its disc
SHAFT_D = 18.0
FLANGE = (44.0, 4.0)
COLLAR_H = S.FLOOR_H + S.RUN_GAP - S.BEARING_W    # floors 2-4: 83.5
COLLAR_FLOOR1_H = 34.0                             # floor 1, on a cellar pedestal (shortest that fits the 45° steps)
PEDESTAL_Z = S.floor_z(1) - HUB_H - COLLAR_FLOOR1_H  # top of the cellar's pedestal


def hub_profile() -> bd.Face:
    """Half-section of the hub on XZ (x = radius), z = 0 at the hub's underside."""
    r_p, r_l, r_o = POCKET_D / 2, LIP_BORE / 2, HUB_D / 2
    pts = [(r_p + 0.4, 0), (r_o - 0.6, 0), (r_o, 0.6), (r_o, HUB_H), (r_l, HUB_H), (r_l, S.BEARING_W),
           (r_p, S.BEARING_W), (r_p, 0.4)]          # 0.4 entry chamfer on the bearing pocket
    return bd.make_face(bd.Polyline(*[(x, 0, z) for x, z in pts], close=True))


def collar_profile(height: float) -> bd.Face:
    """Half-section of a collar, z = 0 at its bottom boss."""
    rb, rn, rs, rf = BORE / 2, NECK[0] / 2, SHAFT_D / 2, FLANGE[0] / 2
    f_bot = height - BOSS[1] - FLANGE[1]
    cone_bot = f_bot - (rf - rs)                  # 45 deg cone under the flange: no supports
    assert cone_bot >= BOSS[1] + NECK[1] + (rs - rn), f"collar {height} mm too short for its 45 deg cone"
    nb = BOSS[1] + (rn - BOSS[0] / 2)             # 45 deg step boss -> neck, no ledge
    pts = [(rb, 0), (BOSS[0] / 2, 0), (BOSS[0] / 2, BOSS[1]), (rn, nb),
           (rn, BOSS[1] + NECK[1]), (rs, BOSS[1] + NECK[1] + (rs - rn)), (rs, cone_bot), (rf, f_bot),
           (rf, height - BOSS[1]), (BOSS[0] / 2, height - BOSS[1]), (BOSS[0] / 2, height),
           (rb, height)]
    return bd.make_face(bd.Polyline(*[(x, 0, z) for x, z in _clean(pts)], close=True))


def _clean(pts):
    """Drop a point that repeats the one before it (a zero-length sketch line)."""
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) > 1e-9 or abs(p[1] - out[-1][1]) > 1e-9:
            out.append(p)
    return out


def _revolve(face):
    return bd.revolve(face, bd.Axis.Z, 360)


def hub_body() -> bd.Part:
    hub = _revolve(hub_profile())
    for k in range(S.CLICKS):
        a = math.radians(S.click_angle(k))
        hub -= bd.Cylinder(MAG_POCKET[0] / 2, MAG_POCKET[1],
                           align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Location((S.CLICK_R * math.cos(a), S.CLICK_R * math.sin(a), 0)))
    for ang in SCREW_ANG:
        a = math.radians(ang)
        at = (SCREW_R * math.cos(a), SCREW_R * math.sin(a), 0)
        hub -= bd.Cylinder(1.7, HUB_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location(at))
        hub -= bd.Cylinder(3.2, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location(at))
    hub.label, hub.color = "hub", PETG
    return hub


def collar(height: float) -> bd.Part:
    c = _revolve(collar_profile(height))
    f_bot = height - BOSS[1] - FLANGE[1]
    # magnet goes in from the top, flush, facing the hub's magnets across the 1 mm boss gap
    c -= bd.Cylinder(MAG_POCKET[0] / 2, MAG_POCKET[1],
                     align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
        bd.Location((S.CLICK_R, 0, height - BOSS[1])))
    # M3 grub insert: runs out through the outer surface so a key can reach it
    insert = bd.Cylinder(2.0, FLANGE[0] / 2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    c -= insert.rotate(bd.Axis.Y, 90).moved(bd.Location((0, 0, BOSS[1] + NECK[1] + 6)))
    c.label, c.color = "collar", "#5a5d63"
    return c


# ---- staged models: one per step, for the process frames ---------------------------
@model
def hub_00_sketch():
    a, b = hub_profile(), collar_profile(COLLAR_FLOOR1_H).moved(bd.Location((0, 0, -COLLAR_FLOOR1_H - 4)))
    a.label, a.color, b.label, b.color = "hub section", PETG, "collar section", "#5a5d63"
    return bd.Compound(children=[a, b])


@model
def hub_01_revolved():
    p = _revolve(hub_profile())
    p.label, p.color = "hub", PETG
    return p


@model
def hub_02_magnets():
    p = _revolve(hub_profile())
    for k in range(S.CLICKS):
        a = math.radians(S.click_angle(k))
        p -= bd.Cylinder(MAG_POCKET[0] / 2, MAG_POCKET[1], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Location((S.CLICK_R * math.cos(a), S.CLICK_R * math.sin(a), 0)))
    p.label, p.color = "hub", PETG
    return p


@model
def hub():
    return hub_body()


@model
def hub_print():
    """The hub as it prints: top face on the bed, bearing pocket and magnets open upward."""
    p = hub_body().rotate(bd.Axis.X, 180).moved(bd.Location((0, 0, HUB_H)))
    p.label = "hub"
    return p


@model
def collar_floor1():
    return collar(COLLAR_FLOOR1_H)


@model
def collar_floors_2_4():
    return collar(COLLAR_H)


@model
def hub_click_test():
    """15-minute coupon: a hub on a short collar. Print both, add magnets + a 608, feel the clicks."""
    c = collar(COLLAR_FLOOR1_H)
    h = hub_body().moved(bd.Location((0, 0, COLLAR_FLOOR1_H)))
    return bd.Compound(children=[c, h], label="hub_click_test")


if __name__ == "__main__":
    hub_00_sketch()
    hub_01_revolved()
    hub_02_magnets()
    hub()
    hub_print()
    collar_floor1()
    collar_floors_2_4()
    hub_click_test()
