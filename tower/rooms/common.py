"""Shared by every room: where things may stand, how floors are assembled, the rune alphabet.

Two kinds of prop:
- disc props stand on a floor disc and turn with it: r <= 104, clear of the 8 sockets, the stair and
  the stair hole;
- wall props are glued to the FIXED wall section: r >= 105, outside every stair's sweep. They are the
  ones the lens can rely on: framing at the open edge, reliefs and shelves at the back.
Coordinates are the disc's own (z = 0 at the disc's underside), with the disc at click 0.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build123d as bd  # noqa: E402

import spec as S  # noqa: E402
import wall as W  # noqa: E402
import stair as ST  # noqa: E402
from floor_disc import floor_disc, UP_HOLES, CHANNEL_R, HOLE_SPAN  # noqa: E402,F401

Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
TOP = S.DISC_T
SEC_Z0 = -S.RUN_GAP / 1.0                       # the wall section's foot, under the disc's underside
WALL_PROP_R = (105.0, W.R_IN)
DISC_PROP_MAX_R = 104.0
CEILING = S.FLOOR_H + S.RUN_GAP - 1.5           # wall props stop here (the next disc is at 90.5)
STONE, WOOD, IRON, PARCHMENT, CYAN = "#8a8780", "#5b4434", "#3b3936", "#e9dfc7", "#6fd6e0"

# Each floor: which click its stair hole is at, and which click its own stair tops out at.
# Chosen so the flight (126°) misses its own hole and the wire up-holes at 60/90/120°.
LAYOUT = {1: {"hole": 4, "stair": 7}, 2: {"hole": 5, "stair": 0}, 3: {"hole": 4, "stair": 0}, 4: {"hole": 6, "stair": None}}


def polar(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


def at(r, deg, z=0.0, face=None):
    """Location at (r, deg); face='in' turns local +X to point at the tower axis."""
    x, y = polar(r, deg)
    rot = 0.0 if face is None else (deg + 180.0 if face == "in" else deg)
    return bd.Location((x, y, z), (0, 0, rot))


def band(r0, r1, a0, a1, z0, z1):
    prof = bd.make_face(bd.Polyline((r0, 0, z0), (r1, 0, z0), (r1, 0, z1), (r0, 0, z1), close=True))
    return bd.revolve(prof, bd.Axis.Z, a1 - a0).rotate(bd.Axis.Z, a0)


def disc_for(n):
    d = floor_disc(LAYOUT[n]["hole"], collar_above=n < 4)
    k = LAYOUT[n]["stair"]
    if k is not None:
        d -= bd.Compound(children=ST.disc_pin_holes(k))
    d.label = f"floor {n} disc"
    return d


def stair_for(n):
    k = LAYOUT[n]["stair"]
    return None if k is None else ST.stair(k)


def wall_for(n):
    w = W.wall_section(n).moved(bd.Location((0, 0, SEC_Z0)))
    w.label = f"wall {n}"
    return w


def hole_prism(n, h=90.0):
    a = S.click_angle(LAYOUT[n]["hole"])
    return band(S.STAIR_BAND[0] - 1, S.STAIR_BAND[1] + 1, a - HOLE_SPAN / 2 - 1, a + HOLE_SPAN / 2 + 1, 0, h)


def up_hole(deg):
    return polar(CHANNEL_R, deg)


def wire_down(x, y, z_top, d=1.6):
    """A wire hole from z_top straight down through the prop's foot (and onto the disc's up-hole)."""
    return bd.Cylinder(d / 2, z_top + 1, align=Z).moved(bd.Location((x, y, -0.5)))


def clip_to_wall(part, r_back=W.R_IN):
    """Trim anything behind the wall's inner face, so a wall prop meets it face to face."""
    return part & bd.Cylinder(r_back, 400, align=Z).moved(bd.Location((0, 0, -100)))


# ---- runes: an alphabet drawn for this tower. Strokes in a 4 × 8 box, (u, v) -------------------
RUNES = {
    "echo": [((0, 0), (0, 8)), ((0, 8), (4, 5)), ((0, 4), (4, 1))],
    "ask": [((2, 0), (2, 8)), ((2, 6), (0, 8)), ((2, 6), (4, 8)), ((2, 2), (4, 0))],
    "answer": [((0, 0), (0, 8)), ((4, 0), (4, 8)), ((0, 6), (4, 2))],
    "mirror": [((0, 8), (2, 4)), ((2, 4), (4, 8)), ((2, 4), (2, 0))],
    "void": [((0, 0), (4, 8)), ((0, 8), (1.6, 4.8))],
    "page": [((0, 0), (0, 8)), ((0, 8), (3.5, 6.5)), ((3.5, 6.5), (0, 4.5))],
    "light": [((2, 0), (2, 8)), ((0, 5), (2, 8)), ((4, 5), (2, 8))],
}
STROKE = (0.8, 0.6)                              # width, depth


def rune_cuts(word, plane: bd.Plane, scale=1.0, pitch=11.0):
    """Carve a column of runes into the face `plane` (its z points out of the face), bottom rune first."""
    cuts = []
    for i, name in enumerate(word):
        for (u0, v0), (u1, v1) in RUNES[name]:
            u0, v0, u1, v1 = (u0 - 2) * scale, v0 * scale + i * pitch, (u1 - 2) * scale, v1 * scale + i * pitch
            L = math.hypot(u1 - u0, v1 - v0)
            g = bd.Box(L + STROKE[0], STROKE[0], 2 * STROKE[1])
            loc = plane.location * bd.Location(((u0 + u1) / 2, (v0 + v1) / 2, 0), (0, 0, math.degrees(math.atan2(v1 - v0, u1 - u0))))
            cuts.append(loc * g)
    return cuts


def floor_model(n, disc_props, wall_props, extra=()):
    kids = [disc_for(n), wall_for(n)]
    st = stair_for(n)
    if st is not None:
        kids.append(st)
    kids += list(disc_props) + list(wall_props) + list(extra)
    return bd.Compound(children=kids)
