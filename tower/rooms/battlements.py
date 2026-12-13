"""Floor 4, the Unbuilt Battlements (Chapter 4: the missing piece). Cool moonlight.

On the disc (turns): the empty plinth on the tower's axis, with a Ø33 piece socket and a blank
plaque; a wooden jib crane over the 90° up-hole, its lantern lit, a stone hanging from its hook.
On the wall (fixed): three scaffold frames, set flat as chords of the wall so they print flat (no
bridges at all), tied to the wall by putlogs, rising past the wall top as building does.
The crenellations are on the roof crown (tower/roof.py): everything above the wall top lifts off.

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
from floor_disc import SOCKET_DEPTH, MAG_POCKET  # noqa: E402

ROOM = "Battlements"
N = 4
MOON = "#cfe3ff"

# ---- the empty plinth (on the column base: its step tops out at z 11.4) ---------------------------
BASE_TOP = S.DISC_T - 0.2 + 4.0 + 1.6
PLINTH = dict(flats=(44.0, 40.0, 42.0), heights=(4.0, 16.0, 3.0))   # foot, die, cap: across-flats and height
PLAQUE = (11.0, 7.0, 0.8)                                          # blank: "How to Win" is a blank page
PEG = (8.0, 4.5)                                                   # radius, depth: locates in the disc's centre hole
_pz = BASE_TOP + sum(PLINTH["heights"])
PLINTH_SOCKET = (0.0, 0.0, _pz - SOCKET_DEPTH)

# ---- cut stone waiting to go up: (r, deg, l, w, h, turn) --------------------------------------------
BLOCKS = [(92.0, 168.0, 11.0, 7.0, 6.0, 4.0), (92.6, 167.0, 10.0, 6.5, 5.5, -7.0), (91.5, 181.0, 9.0, 6.5, 6.0, 15.0)]
ON = (None, 0, None)                       # what each block sits on: block 1 on block 0, the others on the floor

# ---- crane: drawn in its own plane (u = radius, v = height above the disc top) ---------------------
CRANE_AT = 90.0
CRANE_T = 6.0                                 # thickness of the timbers (tangential)
MAST = (C.CHANNEL_R, 6.0, 98.0)               # centre radius, width, height: on the up-hole
CRANE_BEAMS = [                               # (u0, v0, u1, v1, width): set out by eye
    (79.0, 2.5, 102.8, 2.5, 5.0),             # sill
    (82.0, 4.5, 92.5, 34.0, 3.4),             # front strut
    (101.0, 4.5, 97.5, 26.0, 3.0),            # back strut
    (44.0, 93.5, 98.0, 93.5, 4.4),            # jib
    (92.5, 64.0, 66.0, 91.5, 3.2),            # jib brace
]
ROPE = (47.5, 91.5, 68.0, 1.4)                # u, from v, to v, thickness
ROPE_TWISTS = 11                               # lay grooves along the hanging rope (a three-strand twist reads as diagonals)
LAY = (30.0, 0.4, 0.5)                         # lay angle°, groove depth, groove width
TOOLING = (1.3, 0.4, 0.5, 18.0)                # chisel-mark pitch, depth, width, angle° across the block top
HOOK_STONE = (8.0, 7.0, 6.0)                  # hangs under the rope
LANTERN = (6.0, 7.5)                          # on the mast head: width, height

# ---- scaffold frames: (centre deg, width, top, ledgers v, braces as (ledger i, ledger j, rising left?)) -
SCAFFOLD_D = 105.2                            # the frame's room face, as a chord distance
SCAFFOLD_T = 3.0
SCAFFOLDS = [
    (70.0, 50.0, 112.0, (31.0, 57.5, 84.0, 108.0), [(0, 1, True), (2, 3, False)], (1, 2)),
    (110.0, 48.0, 101.0, (24.0, 52.0, 77.0, 97.5), [(1, 2, True)], (2,)),
    (241.0, 46.0, 88.0, (28.5, 55.0, 83.5), [(0, 1, False), (1, 2, True)], (0,)),
]
POST, LEDGER, BRACE, BOARD = 3.0, 2.4, 2.0, 4.0


def _plane(deg):
    """The room face's plane, a chord SCAFFOLD_D from the axis: local x toward the axis, y along it, z up."""
    return C.at(SCAFFOLD_D, deg, 0.0, face="in")


# ---- plinth ---------------------------------------------------------------------------------------
def _oct(flats, h):
    return bd.extrude(bd.RegularPolygon(flats / 2 / math.cos(math.pi / 8), 8, major_radius=True, rotation=22.5), h)


def plinth():
    f, h = PLINTH["flats"], PLINTH["heights"]
    z = BASE_TOP
    foot = bd.chamfer(_oct(f[0], h[0]).edges().group_by(bd.Axis.Z)[-1], (f[0] - f[1]) / 2 - 0.01).moved(bd.Location((0, 0, z)))   # 45° up to the die: prints upside down unsupported
    die = _oct(f[1], h[1]).moved(bd.Location((0, 0, z + h[0])))
    cap = _oct(f[2], h[2])
    cap = bd.chamfer(cap.edges().group_by(bd.Axis.Z)[0], 0.99).moved(bd.Location((0, 0, z + h[0] + h[1])))   # 45° under the cap
    p = foot + die + cap
    p += bd.Cylinder(PEG[0], PEG[1], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0, 0, z)))
    sx, sy, sz = PLINTH_SOCKET
    p -= bd.Cylinder(S.SOCKET_D / 2, SOCKET_DEPTH + 1, align=C.Z).moved(bd.Location((sx, sy, sz)))
    p -= bd.Cylinder(MAG_POCKET[0] / 2, MAG_POCKET[1], align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((sx, sy, sz)))
    pw, ph, pd = PLAQUE                                   # the blank plaque faces the lens
    p -= bd.Box(pw, 2 * pd, ph).moved(bd.Location((0, -f[1] / 2, z + h[0] + h[1] / 2)))
    chip = bd.Box(3.2, 3.2, 3.2).rotate(bd.Axis.Z, 30).rotate(bd.Axis.X, 25)
    p -= chip.moved(bd.Location((f[2] / 2 * 0.92, f[2] / 2 * 0.38, z + sum(h))))   # a corner knocked off the cap
    p.label, p.color = "empty plinth", C.STONE
    return p


# ---- crane ----------------------------------------------------------------------------------------
def _beam(u0, v0, u1, v1, w, t=CRANE_T):
    L = math.hypot(u1 - u0, v1 - v0)
    b = bd.Box(L, t, w).rotate(bd.Axis.Y, -math.degrees(math.atan2(v1 - v0, u1 - u0)))
    return b.moved(bd.Location(((u0 + u1) / 2, 0, (v0 + v1) / 2)))


def _crane_place(part):
    """The crane's plane is the radial plane at CRANE_AT: u along the radius, v up."""
    return bd.Location((0, 0, C.TOP), (0, 0, CRANE_AT)) * part


def _crane_local():
    """The crane in its own plane: x = u (radius), z = v (height above the disc), timbers 6 thick in y."""
    u, w, h = MAST
    c = bd.Box(w, CRANE_T, h, align=C.Z).moved(bd.Location((u, 0, 0)))
    for b in CRANE_BEAMS:
        c += _beam(*b)
    lw, lh = LANTERN
    lan = bd.chamfer(bd.Box(lw, lw, lh, align=C.Z).edges().group_by(bd.Axis.Z)[-1], 1.6).moved(bd.Location((u, 0, h)))
    for a in (0, 90):
        lan -= bd.Box(1.2, lw + 1, 3.4, align=C.Z).rotate(bd.Axis.Z, a).moved(bd.Location((u, 0, h + 1.6)))
    lan -= bd.Cylinder(1.3, 3.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((u, 0, h + lh)))
    c += lan
    ru, rv0, rv1, rt = ROPE
    rope = bd.Box(rt, rt, rv0 - rv1 + 0.5, align=C.Z).moved(bd.Location((ru, -CRANE_T / 2 + rt / 2, rv1 - 0.5)))   # on the back face: prints on the plate
    pitch = (rv0 - rv1 - 2.0) / (ROPE_TWISTS - 1)
    ang, dep, gw = LAY
    for k in range(ROPE_TWISTS):                      # cut into the free (top-in-print) face and notching both edges
        g = bd.Box(rt + 1.6, 2 * dep, gw).rotate(bd.Axis.Y, ang)
        rope -= g.moved(bd.Location((ru, -CRANE_T / 2 + rt, rv1 + 1.0 + k * pitch)))
    c += rope
    c -= bd.Cylinder(0.8, h + lh, align=C.Z).moved(bd.Location((u, 0, -0.5)))       # wire up the mast
    for v in (12.0, 47.0, 81.0):                                                     # pegged joints
        c -= bd.Box(w + 1, 0.6, 0.6).moved(bd.Location((u, CRANE_T / 2, v)))
    return c


def crane_parts():
    c = _crane_place(_crane_local())
    c.label, c.color = "crane", C.WOOD
    ru, rv0, rv1, rt = ROPE
    sl, sw, sh = HOOK_STONE
    st = bd.chamfer(bd.Box(sl, sw, sh, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).edges(), 0.7)
    st -= bd.Box(sl + 1, 0.6, 0.5).moved(bd.Location((0, sw / 2, -sh / 2)))                    # the rope's sling round it
    st = _crane_place(st.moved(bd.Location((ru, -CRANE_T / 2 + rt / 2, rv1)))) - c       # the rope's end sits in it
    st.label, st.color = "hoisted stone", C.STONE
    return [c, st]


# ---- scaffolding ----------------------------------------------------------------------------------
def scaffold(deg, width, top, ledgers, braces, boards, flat=False):
    """One frame, drawn flat (u along the chord, v up), then stood in its chord plane (flat=True: laid
    room face down for printing)."""
    v0 = C.TOP + 1.5
    hw = width / 2
    f = bd.Part()
    posts = (-hw + POST / 2, hw - POST / 2)
    for u in posts:
        f += bd.Box(SCAFFOLD_T, POST, top - v0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((0, u, v0)))
    for v in ledgers:
        f += bd.Box(SCAFFOLD_T, width, LEDGER, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER)).moved(bd.Location((0, 0, v)))
    for i, j, rising_left in braces:
        a, b = ledgers[i], ledgers[j]
        u0, u1 = (posts[1], posts[0]) if rising_left else (posts[0], posts[1])
        L = math.hypot(u1 - u0, b - a)
        br = bd.Box(SCAFFOLD_T - 0.6, L, BRACE, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER))
        br = br.rotate(bd.Axis.X, math.degrees(math.atan2(b - a, u1 - u0)))
        f += br.moved(bd.Location((0, (u0 + u1) / 2, (a + b) / 2)))
    for i in boards:                                         # a toe board on the room face, laid on the ledger
        f += bd.Box(0.8, width - 2 * POST - 1.0, BOARD, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Location((0, 0.6, ledgers[i] + LEDGER / 2)))
    f = f.moved(bd.Location((-0.8, 0, 0)))                   # the boards stand proud of the frame's face ...
    putlogs = []                                             # ... and putlogs tie it back into the wall
    for u in posts:
        for v in [v for v in ledgers if v < C.CEILING - 2]:        # none above the wall top: the roof lifts there
            putlogs.append(bd.Box(12.0, LEDGER, LEDGER, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER)).moved(
                bd.Location((-SCAFFOLD_T - 0.8 + 0.01, u, v))))
    for u, v in _crossings(posts, ledgers):          # a square lashing at every post-ledger crossing: an X of cord over a frapping turn
        lash = bd.Box(1.0, POST + 1.0, 1.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
        for a in (45, -45):
            lash += bd.Box(1.0, 0.9, LEDGER + POST, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)).rotate(bd.Axis.X, a)
        f += lash.moved(bd.Location((-1.0, u, v)))
    p = C.clip_to_wall(_plane(deg) * (f + bd.Compound(children=putlogs)))
    if flat:
        p = (_plane(deg).inverse() * p).rotate(bd.Axis.Y, 90)
        p = p.moved(bd.Location((0, 0, -p.bounding_box().min.Z)))
    p.label, p.color = "scaffold", C.WOOD
    return p


def _crossings(posts, ledgers):
    return [(u, v) for u in posts for v in ledgers]


def lashings_count(spec):
    deg, width, top, ledgers, *_ = spec
    hw = width / 2
    return len(_crossings((-hw + POST / 2, hw - POST / 2), ledgers))


def scaffolds():
    return [scaffold(*s) for s in SCAFFOLDS]


def _tool_marks(l, w, h, i):
    """Parallel claw-chisel strokes across the top bed, the angle changing block to block as a mason works."""
    pitch, dep, gw, ang = TOOLING
    ang = ang + 25 * i
    cuts, n = [], int((l - 2.4) / pitch)
    for k in range(n):
        x = -l / 2 + 1.2 + (k + 0.5) * pitch
        g = bd.Box(gw, w - 2.0, 2 * dep).rotate(bd.Axis.Z, ang).moved(bd.Location((x, 0, h)))
        cuts.append(g & bd.Box(l - 1.6, w - 1.6, 2 * dep, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).moved(bd.Location((0, 0, h))))
    return cuts


def stone_blocks(tooled=True):
    out, tops = [], []
    for i, (r, a, l, w, h, turn) in enumerate(BLOCKS):
        base = 0.0 if ON[i] is None else tops[ON[i]]
        z = C.TOP + base
        b = bd.chamfer(bd.Box(l, w, h, align=C.Z).edges(), 0.6)
        b -= bd.Box(l + 1, 0.6, 0.5).moved(bd.Location((0, -w / 2, h * 0.55)))      # a mason's line scored along it
        if tooled:
            b -= bd.Compound(children=_tool_marks(l, w, h, i))
        out.append(C.at(r, a, z) * b.rotate(bd.Axis.Z, turn))
        tops.append(base + h)
    fused = out[0]
    for b in out[1:]:
        fused += b
    fused.label, fused.color = "cut stone", C.STONE
    return fused


def disc_props():
    return [plinth()] + crane_parts() + [stone_blocks()]


def wall_props():
    return scaffolds()


hx, hy = C.up_hole(CRANE_AT)
LED_PATHS = [[(hx, hy, C.TOP + MAST[2] + LANTERN[1] - 2.0), (hx, hy, 0.0)]]
LED_COUNT = 1


@model
def battlements_01_plinth():
    return plinth()


@model
def battlements_02_crane():
    return bd.Compound(children=crane_parts())


@model
def battlements_03_scaffolding():
    return bd.Compound(children=scaffolds())


def battlements_props():
    return disc_props() + wall_props()


@model
def battlements_04_stone():
    return stone_blocks()


@model
def battlements_print_crane():
    c = _crane_local().rotate(bd.Axis.X, 90)
    return c.moved(bd.Location((-c.bounding_box().min.X, 0, -c.bounding_box().min.Z)))


@model
def battlements_print_scaffolds():
    """Laid flat in rows that wrap at 200 mm, so the plate stays inside the P2S's 246 × 246."""
    out, x, y, row_d = [], 0.0, 0.0, 0.0
    for sc in SCAFFOLDS:
        f = scaffold(*sc, flat=True)
        bb = f.bounding_box()
        if x and x + bb.size.X > 200.0:
            x, y, row_d = 0.0, y + row_d + 6.0, 0.0
        out.append(f.moved(bd.Location((x - bb.min.X, y - bb.min.Y, 0))))
        x += bb.size.X + 6.0
        row_d = max(row_d, bb.size.Y)
    return bd.Compound(children=out)


@model
def battlements_print_plinth():
    p = plinth().rotate(bd.Axis.X, 180)
    return p.moved(bd.Location((0, 0, -p.bounding_box().min.Z)))


@model
def floor4():
    return C.floor_model(N, disc_props(), wall_props())


if __name__ == "__main__":
    battlements_01_plinth()
    battlements_02_crane()
    battlements_03_scaffolding()
    battlements_print_crane()
    battlements_print_scaffolds()
    battlements_print_plinth()
    battlements_04_stone()
    floor4()
