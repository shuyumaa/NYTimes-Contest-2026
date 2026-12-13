"""Game tokens for the Tower of 2026 (Task 14).

- Static: Ø20 × 3 disc with three engraved ripples, the noise of answers you didn't work out.
- Insight: Ø20 × 3 disc with an open book raised 0.6 mm on top.
- Memory tile: 30 × 40 × 3 with a 26 × 36 × 0.6 recess for one of the film's stills, and a
  thumb notch to lift the print out.

They print flat side down, no supports.
Check: cad run tests/check_tokens.py
"""
import build123d as bd
from cad import model

D, H = 20.0, 3.0
CHAMFER = 0.4                          # the bed edge, so the first layer doesn't flare
RIPPLES = (3.2, 5.6, 8.0)              # groove radii (mm)
GROOVE = (0.6, 0.5)                    # width, depth
BOOK = dict(w=6.4, h=9.0, gap=0.8, t=0.6, tilt=6.0)    # each leaf w × h, spine gap, relief, splay (deg)
TILE = (30.0, 40.0, 3.0)
RECESS = (26.0, 36.0, 0.6)
NOTCH_R = 3.0                          # thumb notch at one short edge of the recess


def disc():
    d = bd.Cylinder(D / 2, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return bd.chamfer(d.edges().group_by(bd.Axis.Z)[0], CHAMFER)


def ripples():
    cut = None
    for r in RIPPLES:
        ring = (bd.Cylinder(r + GROOVE[0] / 2, GROOVE[1], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
                - bd.Cylinder(r - GROOVE[0] / 2, GROOVE[1], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)))
        cut = ring if cut is None else cut + ring
    return cut.moved(bd.Location((0, 0, H)))


def static_token_part():
    t = disc() - ripples()
    t.label, t.color = "static token", "#5b615c"
    return t


def open_book():
    """Two leaves splayed from a spine, raised from the top face (the spine sinks 0.2 into it)."""
    b = BOOK
    leaves = []
    for side in (-1, 1):
        leaf = bd.Box(b["w"], b["h"], b["t"] + 0.2, align=(bd.Align.MIN if side > 0 else bd.Align.MAX, bd.Align.CENTER, bd.Align.MIN))
        leaf = leaf.moved(bd.Location((side * b["gap"] / 2, 0, H - 0.2)))
        leaves.append(leaf.rotate(bd.Axis.Z, -side * b["tilt"]))
    return leaves[0] + leaves[1]


def insight_token_part():
    t = disc() + open_book()
    t.label, t.color = "insight token", "#e6dcc4"
    return t


def memory_blank():
    w, d, h = TILE
    b = bd.Box(w, d, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    b = bd.fillet(b.edges().filter_by(bd.Axis.Z), 1.2)
    return bd.chamfer(b.edges().group_by(bd.Axis.Z)[0], CHAMFER)


def memory_recess():
    w, d, t = RECESS
    return bd.Box(w, d, t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0, 0, TILE[2])))


def memory_notch():
    """A half-round dip past the recess's short edge, so a fingernail lifts the print; only the part outside the recess."""
    c = bd.Cylinder(NOTCH_R, RECESS[2], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
        bd.Location((0, RECESS[1] / 2, TILE[2])))
    return c - memory_recess()


def memory_tile_part():
    t = memory_blank() - memory_recess() - memory_notch()
    t.label, t.color = "memory tile", "#4e3440"
    return t


@model
def static_token():
    return static_token_part()


@model
def insight_token():
    return insight_token_part()


@model
def memory_tile():
    return memory_tile_part()


if __name__ == "__main__":
    static_token()
    insight_token()
    memory_tile()
