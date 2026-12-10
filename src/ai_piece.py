"""Piece 01 — Artificial Intelligence.

A four-point sparkle (the icon AI wears in 2026) standing upright in the standard base.
Two printed parts: the sparkle prints lying flat (no supports) and slots into the base.
Built in stages so each step can be shown on its own (renders/process/ai_piece/).
Check: cad model dfm "$ID" --process printing --technology fdm --material pla
"""
import math
import build123d as bd
from cad import model

from base import piece_base, BASE_H

BLUE = "#2f6bff"
BASE_GREY = "#e8e8e8"
STAR_R = 16.0        # sparkle radius before rounding (~33 mm tip to tip)
CURVE = 4.5          # slim arms. History: 2.6 diamond, 4.0 thin tips, 3.4+blunt 0.72 stubby
TIP_BLUNT = 0.97     # trim the needle point before rounding
ROUND = 0.9          # offset the outline: rounded tips ~1.8 mm wide, strong enough to handle
THICK = 7.0          # sparkle thickness
EDGE = 0.6           # chamfer around both faces: catches light on camera
STEM_W = 4.0         # stem that joins the bottom tip to the tab
TAB_H = 2.5          # tab into the base (3.0 left a 0.5 mm floor over the magnet; now 1.0)
FIT = 0.2            # clearance per side, tab in slot
CHAPTER = "01"


# ---- Stage 2: the sketch ------------------------------------------------------
def sparkle_face(r, blunt=TIP_BLUNT, rnd=ROUND, n=160):
    """2D four-point sparkle on z=0, tips rounded by an outward offset."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        pts.append((r * math.copysign(abs(c) ** CURVE, c), r * math.copysign(abs(s) ** CURVE, s)))
    face = bd.make_face(bd.Polyline(*pts, close=True)) & bd.Circle(r * blunt)
    if rnd:
        face = bd.offset(face, rnd, kind=bd.Kind.ARC)
    return face


@model
def stage2_sketch():
    f = sparkle_face(STAR_R)
    f.label = "sparkle sketch"
    f.color = BLUE
    return f


# ---- Stage 3 (v1, rejected): twisted tower — lost the icon ---------------------
def sparkle_tower(steps=7, h=38.0, twist=60.0, top=0.28):
    secs = []
    for i in range(steps):
        k = i / (steps - 1)
        f = sparkle_face(13.0 * (1 - (1 - top) * k)).rotate(bd.Axis.Z, twist * k)
        secs.append(f.moved(bd.Location((0, 0, h * k))))
    t = bd.loft(secs)
    t.label, t.color = "sparkle tower v1", BLUE
    return t


@model
def stage3a_tower_rejected():
    return sparkle_tower()


# ---- Stage 3 (v2): the flat sparkle, modelled as it prints (lying flat) --------
def sparkle_flat():
    reach = STAR_R * TIP_BLUNT + ROUND
    outline = sparkle_face(STAR_R) + bd.Rectangle(
        STEM_W, reach + TAB_H, align=(bd.Align.CENTER, bd.Align.MAX))
    body = bd.extrude(outline, THICK)
    rim = body.edges().filter_by(bd.Axis.Z, reverse=True)   # outline edges, top and bottom
    rim = rim.filter_by(lambda e: e.center().Y > -reach + 0.01)  # leave the tab square
    body = bd.chamfer(rim, EDGE)
    body.label, body.color = "sparkle", BLUE
    return body


@model
def stage3b_sparkle():
    return sparkle_flat()


# ---- Stage 4: the base, with a slot and the chapter number ---------------------
def ai_base():
    b = piece_base(BASE_GREY)
    slot = bd.Box(STEM_W + 2 * FIT, THICK + 2 * FIT, TAB_H + 0.3,
                  align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    b = b - slot.moved(bd.Location((0, 0, BASE_H)))
    num = bd.extrude(bd.Text(CHAPTER, 7.0, font_style=bd.FontStyle.BOLD, rotation=180), -0.6)
    b = b - num.moved(bd.Location((0, -9.5, BASE_H)))
    b.label, b.color = "base", BASE_GREY
    return b


@model
def stage4_base():
    return ai_base()


# ---- Stage 5: assembled, sparkle stood up in its slot --------------------------
@model
def ai_piece():
    base = ai_base()
    reach = STAR_R * TIP_BLUNT + ROUND
    # stand it up: flat print -> upright, tab bottom on the slot floor
    s = sparkle_flat().rotate(bd.Axis.X, 90).moved(
        bd.Location((0, THICK / 2, BASE_H - TAB_H + reach + TAB_H)))
    s.label, s.color = "sparkle", BLUE
    return bd.Compound(children=[base, s], label="ai_piece")


if __name__ == "__main__":
    stage2_sketch()
    stage3a_tower_rejected()
    stage3b_sparkle()
    stage4_base()
    ai_piece()
